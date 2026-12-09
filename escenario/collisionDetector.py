"""Detecta choques: golpes del quipu, ataques enemigos, proyectiles y plataformas (como en el Galaga)."""
import pygame


class CollisionDetector:
    @staticmethod
    def overlap(a, b):
        return a.colliderect(b)

    @staticmethod
    def land(entity, prev_bottom, platforms, ground):
        """Apoya a una entidad en el suelo o en una plataforma (solo si cae desde arriba)."""
        entity.on_ground = False
        if entity.y >= ground:
            entity.y, entity.vy, entity.on_ground = ground, 0, True
            return
        if entity.vy >= 0:
            for p in platforms:
                if p.x - 3 < entity.x < p.x + p.w + 3 and prev_bottom <= p.y + 1 <= entity.y + 1:
                    entity.y, entity.vy, entity.on_ground = p.y, 0, True
                    return

    def player_attacks(self, player, enemies, on_hit):
        box = player.attack_box()
        if not box:
            return
        for e in enemies:
            if e.alive and id(e) not in player.hit_ids and box.colliderect(e.rect()):
                player.hit_ids.add(id(e))
                on_hit(e)

    def enemy_attacks(self, enemies, player, on_hit):
        for e in enemies:
            box = e.attack_box()
            if box and not e.attack_landed and box.colliderect(player.rect()):
                e.attack_landed = True
                on_hit(e)

    def projectiles(self, bullets, player, on_hit, on_parry):
        for b in bullets.items:
            if not b.alive:
                continue
            if player.attack_box() and player.attack_box().colliderect(b.rect()):
                b.alive = False
                on_parry(b)
            elif b.rect().colliderect(player.rect()):
                b.alive = False
                on_hit(b)
