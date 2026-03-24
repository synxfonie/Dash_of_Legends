try:
    from pathlib import Path
    from ursina import *
    from ursina.prefabs.health_bar import *
    from ursina.input_handler import *
    
    from panda3d.core import InputDevice
    import random, json
    import questsystem, settings # Intern Modules
    
    app = Ursina(
        borderless=False,
        name="Dash of Legends"
    )
    
    
    # get connected gamepads
    gamepads = base.devices.getDevices(InputDevice.DeviceClass.gamepad)

    if gamepads:
        gamepad_used = True
    else:
        gamepad_used = False

    
    bind("gamepad start", "heal")
    bind("i", "heal")
    
    class Player(Entity):
        def heal(self):
            if not self.heal_cooldown:
                self.hp = self.max_hp
                self.heal_cooldown = True
                invoke(self.reset_heal_cooldown, delay=50)
        def reset_heal_cooldown(self):
            self.heal_cooldown = False
        def __init__(self, **kwargs):
            self.invulnerable=False
            self.coins = 0
            self.hp = 100
            self.max_hp = 100
            self.target_position = None
            self.reset_heal_cooldown()
            super().__init__(**kwargs)
        def on_life_zero(self):
            self.removeNode()
        def not_invulnerable(self):
            self.invulnerable = False
        def damage(self, count):
            if not self.invulnerable:
                self.hp -= count
                self.invulnerable = True
                invoke(self.not_invulnerable, delay=5)
                print("player taked damage " + str(count))
        def update(self):
            vz = held_keys["w"] - held_keys["s"]
            vx = held_keys["d"] - held_keys["a"]
            self.position += ((vx * (self.forward + self.left)) / 75) * self.speed
            self.position += ((vz * ((Vec3.zero - self.forward) + self.left)) / 75) * self.speed
            if self.hp == 0:
                if hasattr(self, "on_life_zero"):
                    self.on_life_zero()
            if self.target_position != None:
                direction = (self.target_position - self.position).normalized()
                print(direction)
                self.position += (direction * time.dt * self.speed) 
                if distance_xz(self.position, self.target_position) <= 1: 
                    self.target_position = None
                    ground.target_marker[-1].removeNode()
        def input(self, key):
            if key == "heal":
                self.heal()
    enemy_list = []
    class Enemy(Entity):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            enemy_list.append(self)
        def destroy(self):
            self.on_destroy()
            if self in enemy_list:
                enemy_list.remove(self)
            self.removeNode()
        def on_life_zero(self):
            self.destroy()
        def on_destroy(self):
            player.coins += self.max_hp * 10
            self.enabled = False
            del self
        def on_click(self):
            if distance(self.position, player.position) <= 5:
                self.damage(5)
        hp = 50
        max_hp = 50
        speed = 4
        target_position = None
        def damage(self, count):
            self.hp -= count
        def update(self):
            if hasattr(self, "hp"):
                if self.hp == 0:
                    if hasattr(self, "on_life_zero"):
                        self.on_life_zero()
                        return
            if hasattr(self, "target_position") and hasattr(self, "parent"):
                if hasattr(self, "position") and self.parent is not None and self.target_position is not None:
                    direction = (self.target_position - self.position).normalized()
                    self.position += direction * self.speed * time.dt
                    if distance(self.target_position, self.position) < 3:
                        player.damage(20)
            if hasattr(self, "target_position") and self.parent is not None:
                self.target_position = player.position
    class Ground(Entity):
        target_marker= []
        def __init__(self, **kwargs):
            kwargs["on_click"] = self.on_click
            super().__init__(**kwargs)
        def on_click(self):
            click_pos = mouse.world_point
            hit_info = send_raycast(click_pos)
            print(hit_info.world_point + Vec3(0, 1, 0))
            target = hit_info.world_point + Vec3(0, 1, 0)
            player.target_position = target
            while len(self.target_marker) > 0:
                self.target_marker[-1].removeNode()
                self.target_marker.remove(self.target_marker[-1])
            self.target_marker.append(Entity(model="cube", color=color.yellow, add_to_scene_entities=False, position = Vec3(target.x, -0.999999999999999999999999999999999999999999999999999, target.z)))
    def send_raycast(origin):
        a = True
        while a:
            b = raycast(origin , camera.rotation, ignore=(player, camera, sky, camera.ui), distance=100000, debug=False)
            if b.entity == ground:
                a = False
        return b
    class Level:
        def __init__(mesh, music=None, sky="sky_default", ground="grass"):
            if callable(mesh):
                mesh = mesh()
            if callable(music):
                music = music()
            if callable(sky):
                sky = sky()
            if callable(ground):
                ground = ground()
            self.mesh_path=mesh
            self.music_path=music
            self.sky=sky
            self.ground=ground
            
        def load():
            ground.texture = self.ground
            sky.texture = self.sky
            music = Audio(
                sound_file_name=self.music_path, 
                volume=1, 
                pitch=1, 
                balance=0, 
                loop=True,
                autoplay=True, 
                auto_destroy=False, 
                group="background"
                )

            levelentity.model = load_model(self.mesh)
    class Arrow(Entity):
        def __init__(self, **kwargs):
            if not "model" in kwargs:
                kwargs["model"] = "cube"
            if not "scale" in kwargs:
                kwargs["scale"] = Vec3(0.5, 0.5, 1)
            super().__init__(**kwargs)
        def update(self):
            if self.intersects().hit:
                hit = self.intersects()
                if type(hit.entity) == Enemy:
                    hit.entity.damage(10)
                    self.removeNode()
            if self:
                self.position += self.forward

    level_path = Path(__file__).parent / "levels" / "json"
    levelentity = Entity(model=Mesh(), collider="mesh")
    player = Player(model="cube", color=color.blue, scale=Vec3(1, 2, 1), collider="box", position = Vec3(0, 1, 0))
    player.speed = 10
    ground = Ground(collider="box", model="plane", position=Vec3(0, -1, 0) ,scale=Vec3(9900, 1, 9900), texture="grass", texture_scale=Vec2(4950.0, 4950.0))
    camera.position = Vec3(22.5, 22.5, 22.5)
    camera.rotation = Vec3(34.046096, -135, -0.000002122278)
    healthbar = HealthBar(bar_color=color.red.tint(-.25), roundness=.5, max_value=100, value=50)
    markerforlook = Entity(visible = False)
    def bow_shoot(entity, click_pos):
        hit_info = send_raycast(click_pos)
        target = hit_info.world_point * Vec3(1, 0, 1)
        print(target)
        print(f"{target} - {player.position} = {target - player.position}")
        markerforlook.position=target
        markerforlook.y = player.y
        rotation = target - player.position
        arrow = Arrow(rotation=rotation, position=player.position, collider="box")
        arrow.look_at(markerforlook)
    def update():
        camera.position = player.position + Vec3(22.5, 22.5, 22.5)
        if player.hp != healthbar.value:
            healthbar.value += player.hp - healthbar.value
    def input(key):
        print(key)
        if key == "h":
            e = Enemy(scale=(1, 2, 1), color=color.orange, model="cube", position=player.position, collider='box')
        if key == "right mouse down":
            click_pos = mouse.world_point
            bow_shoot(entity=player, click_pos=click_pos)
            
        
    sky = Sky()
    app.run()
except Exception as Error:
    raise Error
    exit(1)