"""Ranking en línea: quién terminó la historia más rápido en cada dificultad.

La tabla vive en un servidor pequeño de Cloudflare (carpeta ranking_server/, se publica con
PUBLICAR_RANKING.bat). Su dirección queda en data/ranking.json. Mientras no haya dirección, o si no hay
internet, el ranking se guarda solo en este equipo, para que el juego funcione igual.

Nada de esto detiene el juego: los pedidos se hacen en segundo plano y las pantallas preguntan con
poll() si ya llegó la respuesta. En la PC se usa un hilo con urllib; en el navegador (pygbag) se le pide
a JavaScript que haga el fetch y deje el resultado en una variable que Python va leyendo."""
import json
import os
import sys
import threading
from config import DATA_DIR, BASE_DIR

WEB = sys.platform == 'emscripten'
LOCAL_PATH = os.path.join(BASE_DIR, 'ranking_local.json')
LOCAL_KEY = 'incarry_ranking'
TOP = 10
NAME_MAX = 14


def server_url():
    try:
        with open(os.path.join(DATA_DIR, 'ranking.json'), encoding='utf-8') as f:
            return (json.load(f).get('url') or '').rstrip('/')
    except (OSError, ValueError):
        return ''


def clean_name(name):
    name = ''.join(c for c in name if c.isprintable()).strip()
    return name[:NAME_MAX] or 'Anónimo'


def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f'{m}:{s:02d}'


# --------------------------------------------------------------------------- ranking de este equipo
def _local_store():
    if not WEB:
        return None
    try:
        import platform
        return platform.window.localStorage
    except Exception:
        return None


def _local_load():
    store = _local_store()
    try:
        if store is not None:
            text = store.getItem(LOCAL_KEY)
            return json.loads(text) if text else {}
        if os.path.exists(LOCAL_PATH):
            with open(LOCAL_PATH, encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _local_save(data):
    text = json.dumps(data, ensure_ascii=False)
    store = _local_store()
    try:
        if store is not None:
            store.setItem(LOCAL_KEY, text)
        else:
            with open(LOCAL_PATH, 'w', encoding='utf-8') as f:
                f.write(text)
    except Exception:
        pass


def _local_add(name, dif, seconds):
    data = _local_load()
    rows = data.setdefault(dif, [])
    entry = {'name': name, 'time': round(seconds, 1)}
    rows.append(entry)
    rows.sort(key=lambda r: r['time'])
    del rows[50:]
    _local_save(data)
    return rows.index(entry) + 1 if entry in rows else None


def _local_top(dif):
    return _local_load().get(dif, [])[:TOP]


def _ssl_context():
    """Certificados para HTTPS. Algunos Python de Windows no encuentran los del sistema: se usan los de certifi
    si está instalado."""
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


# --------------------------------------------------------------------------- pedidos en segundo plano
class Request:
    """Un pedido al servidor. done/ok/data se llenan cuando llega la respuesta."""
    _n = 0

    def __init__(self, method, path, body=None):
        Request._n += 1
        self.id = Request._n
        self.done, self.ok, self.data = False, False, None
        url = server_url()
        if not url:
            self.done = True                        # sin servidor: la pantalla usa el ranking local
            return
        full = url + path
        payload = json.dumps(body) if body is not None else None
        if WEB:
            self._start_web(method, full, payload)
        else:
            threading.Thread(target=self._run_desktop, args=(method, full, payload), daemon=True).start()

    # en la PC
    def _run_desktop(self, method, url, payload):
        import urllib.request
        try:
            # Cloudflare rechaza a los programas que se presentan como "Python-urllib": nos presentamos como el juego
            req = urllib.request.Request(url, method=method, data=payload.encode() if payload else None,
                                         headers={'Content-Type': 'application/json', 'Accept': 'application/json',
                                                  'User-Agent': 'InCarry/1.0 (PyGame)'})
            with urllib.request.urlopen(req, timeout=8, context=_ssl_context()) as r:
                self.data = json.loads(r.read().decode('utf-8'))
                self.ok = True
        except Exception as e:
            self.ok = False
            print('ranking: sin conexión con el servidor:', repr(e))
        self.done = True

    # en el navegador
    def _start_web(self, method, url, payload):
        try:
            import platform
            var = f'incarryRank{self.id}'
            opts = {'method': method, 'headers': {'Content-Type': 'application/json'}}
            if payload is not None:
                opts['body'] = payload
            js = (f"window.{var}=null;fetch({json.dumps(url)},{json.dumps(opts)})"
                  f".then(r=>r.text()).then(t=>{{window.{var}=t}}).catch(e=>{{window.{var}='__error__'}});")
            platform.window.eval(js)
            self._var = var
        except Exception:
            self.done = True

    def poll(self):
        if self.done or not WEB or not hasattr(self, '_var'):
            return self.done
        try:
            import platform
            text = getattr(platform.window, self._var)
        except Exception:
            text = '__error__'
        if text is None:
            return False
        text = str(text)
        if text != '__error__':
            try:
                self.data = json.loads(text)
                self.ok = True
            except ValueError:
                self.ok = False
        self.done = True
        return True


def fetch(dif):
    return Request('GET', f'/ranking?dif={dif}')


def submit(name, dif, seconds):
    """Guarda el tiempo en este equipo y lo manda al servidor (si hay)."""
    name = clean_name(name)
    _local_add(name, dif, seconds)
    return Request('POST', '/ranking', {'name': name, 'dif': dif, 'time': round(seconds, 1)})


def rows_from(req, dif):
    """Las filas a mostrar: las del servidor si respondió; si no, las de este equipo."""
    if req is not None and req.ok and isinstance(req.data, dict) and isinstance(req.data.get('top'), list):
        return req.data['top'][:TOP], True
    return _local_top(dif), False
