"""Perspective scene and full 5 km x 5 km city overview map."""
import math
import random
import pygame

GREEN = (75, 255, 130)
DIM_GREEN = (28, 110, 70)
DARK_GREEN = (0, 18, 6)

class Scene:
    CELL_SIZE = 80.0
    FOCAL_LENGTH = 260.0
    CAMERA_HEIGHT = 9.0
    NEAR_PLANE = 4.0

    def __init__(self, width, height, map_size=5000.0):
        self.width, self.height = width, height
        self.map_size = float(map_size)
        # A fresh world seed per program launch; all placements remain fixed during that flight.
        self.world_seed = random.SystemRandom().getrandbits(32)
        self.cells_per_side = math.ceil(self.map_size / self.CELL_SIZE)
        self.clusters = self._make_clusters()
        self.towers = self._make_towers()
        self.buildings_by_cell = self._make_buildings()

    def _make_clusters(self):
        rng = random.Random(self.world_seed ^ 4127)
        centers = []
        while len(centers) < 4:
            x = rng.uniform(650.0, self.map_size-650.0)
            z = rng.uniform(650.0, self.map_size-650.0)
            if all(math.hypot(x-cx, z-cz) >= 1100.0 for cx, cz, _ in centers):
                centers.append((x, z, rng.uniform(390.0, 500.0)))
        return centers

    def _make_towers(self):
        # Exactly three landmarks, one in each of three separate city centers.
        # Three triangular-pyramid landmarks at the top of the requested range.
        return [(cx, cz, 34.0, 34.0, 800.0, True, True)
                for cx, cz, _radius in self.clusters[:3]]

    def _make_buildings(self):
        towers_by_cell = {
            (int(x // self.CELL_SIZE), int(z // self.CELL_SIZE))
            for x, z, *_ in self.towers
        }
        result = {}
        for ix in range(self.cells_per_side):
            for iz in range(self.cells_per_side):
                cell_x = (ix + 0.5) * self.CELL_SIZE
                cell_z = (iz + 0.5) * self.CELL_SIZE
                cluster = next((c for c in self.clusters
                                if math.hypot(cell_x-c[0], cell_z-c[1]) <= c[2]), None)
                if cluster is None or (ix, iz) in towers_by_cell:
                    continue
                seed = self.world_seed ^ (ix * 73856093) ^ (iz * 19349663) ^ 742
                rng = random.Random(seed)
                if rng.random() >= 0.28:
                    continue
                bx = cell_x + rng.uniform(-30.0, 30.0)
                bz = cell_z + rng.uniform(-30.0, 30.0)
                if math.hypot(bx-cluster[0], bz-cluster[1]) > cluster[2]:
                    continue
                building_height = rng.uniform(10.0, 300.0)
                triangle_chance = 0.30 if building_height <= 80.0 else 0.10
                is_triangle = rng.random() < triangle_chance
                building = (bx, bz, rng.uniform(16.0, 28.0),
                            rng.uniform(16.0, 28.0), building_height,
                            False, is_triangle)
                result.setdefault((ix, iz), []).append(building)

        # Add exactly ten isolated buildings outside all four districts.
        outside_rng = random.Random(self.world_seed ^ 8361)
        outside_count = 0
        while outside_count < 10:
            bx = outside_rng.uniform(80.0, self.map_size-80.0)
            bz = outside_rng.uniform(80.0, self.map_size-80.0)
            if any(math.hypot(bx-cx,bz-cz) < radius+100.0
                   for cx,cz,radius in self.clusters):
                continue
            building_height = outside_rng.uniform(10.0, 300.0)
            triangle_chance = 0.30 if building_height <= 80.0 else 0.10
            is_triangle = outside_rng.random() < triangle_chance
            building = (bx,bz,outside_rng.uniform(16.0,28.0),
                        outside_rng.uniform(16.0,28.0), building_height, False,
                        is_triangle)
            key = (int(bx // self.CELL_SIZE), int(bz // self.CELL_SIZE))
            result.setdefault(key, []).append(building)
            outside_count += 1

        for tower in self.towers:
            key = (int(tower[0] // self.CELL_SIZE), int(tower[1] // self.CELL_SIZE))
            result.setdefault(key, []).append(tower)
        return result

    def _draw_map_path(self, surface, project, transform, points):
        segment = []
        def flush():
            if len(segment) > 1:
                pygame.draw.lines(surface, DIM_GREEN, False,
                                  [transform(p[0], p[1]) for p in segment], 1)
            segment.clear()
        for wx, wz in points:
            projected = project(wx, wz)
            if projected is None:
                flush()
                continue
            x, y, _forward, _scale = projected
            if x < -self.width * 2 or x > self.width * 3 or y > self.height * 3:
                flush()
                continue
            segment.append((x, y))
        flush()

    def _draw_building(self, surface, project, transform, building, altitude):
        bx, bz, building_width, building_depth, building_height, is_tower, is_triangle = building
        center = project(bx, bz)
        if center is None:
            return
        _center_x, _base_y, center_depth, _scale = center
        half_w, half_d = building_width * 0.5, building_depth * 0.5
        if is_triangle:
            corners_world = [(bx,bz-half_d),(bx-half_w,bz+half_d),
                             (bx+half_w,bz+half_d)]
        else:
            corners_world = [(bx-half_w,bz-half_d),(bx+half_w,bz-half_d),
                             (bx+half_w,bz+half_d),(bx-half_w,bz+half_d)]
        ground = [project(x, z, 0.0) for x, z in corners_world]
        tops = [project(x, z, building_height) for x, z in corners_world]
        if any(p is None for p in ground):
            return
        ground_xy = [(p[0], p[1]) for p in ground]
        edge_color = GREEN if is_tower else DIM_GREEN

        if is_tower or is_triangle:
            # Triangular base with one pointed apex; no flat roof is drawn.
            apex = project(bx, bz, building_height)
            # If the apex passes above the camera, keep the visible sides up to
            # the top edge of the display instead of dropping the whole tower.
            apex_xy = ((apex[0], apex[1]) if apex is not None
                       else (center[0], -self.height))
            for i in range(len(ground)):
                j = (i+1) % len(ground)
                edge_depth = (ground[i][2] + ground[j][2]) * 0.5
                if edge_depth <= center_depth + max(0.5, center_depth * 0.002):
                    face = [ground_xy[i], ground_xy[j], apex_xy]
                    pygame.draw.polygon(surface, DARK_GREEN,
                                        [transform(x,y) for x,y in face])
                    pygame.draw.lines(surface, edge_color, True,
                                      [transform(x,y) for x,y in face], 1)
        else:
            for i in range(len(ground)):
                j = (i+1) % len(ground)
                edge_depth = (ground[i][2] + ground[j][2]) * 0.5
                if edge_depth < center_depth:
                    top_i = ((tops[i][0],tops[i][1]) if tops[i] is not None
                             else (ground_xy[i][0],-self.height))
                    top_j = ((tops[j][0],tops[j][1]) if tops[j] is not None
                             else (ground_xy[j][0],-self.height))
                    face = [ground_xy[i], ground_xy[j], top_j, top_i]
                    pygame.draw.polygon(surface, DARK_GREEN,
                                        [transform(x,y) for x,y in face])
                    pygame.draw.lines(surface, edge_color, True,
                                      [transform(x,y) for x,y in face], 1)
            # At or above roof level, draw the roof plane so the pilot can see it below.
            if altitude >= building_height and all(p is not None for p in tops):
                roof = [(p[0],p[1]) for p in tops]
                pygame.draw.polygon(surface, (0,12,4),
                                    [transform(x,y) for x,y in roof])
                pygame.draw.lines(surface, edge_color, True,
                                  [transform(x,y) for x,y in roof], 1)

    @staticmethod
    def _inside_triangle(px, pz, a, b, c):
        denominator = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
        if denominator == 0:
            return False
        u = ((b[1]-c[1])*(px-c[0]) + (c[0]-b[0])*(pz-c[1])) / denominator
        v = ((c[1]-a[1])*(px-c[0]) + (a[0]-c[0])*(pz-c[1])) / denominator
        return u >= 0 and v >= 0 and (u+v) <= 1

    def check_collision(self, map_x, map_z, altitude, radius=2.5):
        """Return a building hit only when the point is at/below its roof."""
        if not (0.0 <= map_x <= self.map_size and 0.0 <= map_z <= self.map_size):
            return None
        cell = self.CELL_SIZE
        ix, iz = int(map_x//cell), int(map_z//cell)
        for gx in range(max(0,ix-1), min(self.cells_per_side,ix+2)):
            for gz in range(max(0,iz-1), min(self.cells_per_side,iz+2)):
                for building in self.buildings_by_cell.get((gx,gz), ()):
                    bx,bz,bw,bd,building_height,_tower,triangle = building
                    # Buildings are solid only up to their roof. Flying above
                    # the roof clears the footprint; equality still counts as impact.
                    if altitude > building_height:
                        continue
                    if triangle:
                        points = [(bx,bz-bd/2),(bx-bw/2,bz+bd/2),(bx+bw/2,bz+bd/2)]
                        probes = ((map_x,map_z),(map_x-radius,map_z),
                                  (map_x+radius,map_z),(map_x,map_z-radius),
                                  (map_x,map_z+radius))
                        if any(self._inside_triangle(px,pz,*points) for px,pz in probes):
                            return building
                    elif (abs(map_x-bx) <= bw/2+radius
                          and abs(map_z-bz) <= bd/2+radius):
                        return building
        return None

    def create_missile(self, map_x, map_z, heading, altitude, speed):
        """Create a forward missile that descends toward ground."""
        position = (map_x, map_z, altitude)
        return {
            "start_x": map_x,
            "start_z": map_z,
            "heading": math.radians(heading),
            "speed": max(0.0, float(speed)),
            "start_altitude": altitude,
            "distance": 0.0,
            "previous_endpoint": position,
            "endpoint": position,
        }

    def advance_missile(self, missile, distance_step, max_range=300.0):
        """Advance a missile and destroy the first building it intersects."""
        max_range = max(0.0, float(max_range))
        if max_range == 0.0:
            return True, False
        old_distance = missile["distance"]
        target_distance = min(max_range, old_distance + max(0.0, distance_step))
        distance = old_distance
        sin_heading = math.sin(missile["heading"])
        cos_heading = math.cos(missile["heading"])

        while distance < target_distance:
            distance = min(target_distance, distance + 1.0)
            x = missile["start_x"] + sin_heading * distance
            z = missile["start_z"] + cos_heading * distance
            if not (0.0 <= x <= self.map_size and 0.0 <= z <= self.map_size):
                missile["distance"] = distance
                missile["endpoint"] = (x, z, 0.0)
                return True, False

            missile_altitude = max(
                0.0, missile["start_altitude"] * (1.0 - distance / max_range))
            missile["endpoint"] = (x, z, missile_altitude)
            hit = self.check_collision(x, z, missile_altitude, radius=0.75)
            if hit is not None:
                key = (int(hit[0] // self.CELL_SIZE), int(hit[1] // self.CELL_SIZE))
                self.buildings_by_cell[key].remove(hit)
                self.towers = [tower for tower in self.towers if tower != hit]
                missile["distance"] = distance
                return True, True

        missile["distance"] = target_distance
        return target_distance >= max_range, False

    def draw(self, surface, bank, pitch, heading, map_x, map_z, altitude=500.0, shots=None):
        w, h = self.width, self.height
        horizon_y = int(h * 0.46 + pitch * 3.0)
        horizon_y = max(int(h * 0.27), min(int(h * 0.72), horizon_y))
        # Raise the view downward as altitude increases, revealing roofs below.
        camera_pitch = min(math.atan2(max(altitude, 0.0), 2000.0), math.radians(60.0))
        sin_camera, cos_camera = math.sin(camera_pitch), math.cos(camera_pitch)
        center_x = w // 2
        center = (center_x, horizon_y)
        bank_rotation = -math.radians(bank)
        heading_radians = math.radians(heading)
        sin_heading, cos_heading = math.sin(heading_radians), math.cos(heading_radians)
        focal, near = self.FOCAL_LENGTH, self.NEAR_PLANE

        def transform(x, y):
            dx, dy = x-center[0], y-center[1]
            return (int(center[0]+dx*math.cos(bank_rotation)-dy*math.sin(bank_rotation)),
                    int(center[1]+dx*math.sin(bank_rotation)+dy*math.cos(bank_rotation)))

        def project(wx, wz, world_height=0.0):
            if not (0.0 <= wx <= self.map_size and 0.0 <= wz <= self.map_size):
                return None
            dx, dz = wx-map_x, wz-map_z
            forward = dx*sin_heading + dz*cos_heading
            right = dx*cos_heading - dz*sin_heading
            vertical = world_height - altitude
            depth = forward*cos_camera - vertical*sin_camera
            camera_up = forward*sin_camera + vertical*cos_camera
            if depth <= near:
                return None
            scale = focal/depth
            return int(center_x+right*scale), int(horizon_y-camera_up*scale), depth, scale

        surface.fill((0,8,3))
        if camera_pitch < math.radians(18.0):
            pygame.draw.rect(surface,(0,14,5),(0,horizon_y,w,h-horizon_y))
            pygame.draw.line(surface,GREEN,transform(0,horizon_y),transform(w,horizon_y),1)
        else:
            # At higher altitude the camera points at the ground, so the whole
            # visible background is map rather than a distant artificial horizon.
            surface.fill((0,14,5))

        cell = self.CELL_SIZE
        cell_x, cell_z = int(map_x//cell), int(map_z//cell)
        for ix in range(max(0,cell_x-8), min(self.cells_per_side,cell_x+9)):
            x = ix*cell
            points = [(x,map_z+step) for step in range(-160,161,8)]
            self._draw_map_path(surface,project,transform,points)
        for iz in range(max(0,cell_z-8), min(self.cells_per_side,cell_z+9)):
            z = iz*cell
            points = [(map_x+step,z) for step in range(-160,161,8)]
            self._draw_map_path(surface,project,transform,points)

        nearby = []
        for ix in range(max(0,cell_x-8), min(self.cells_per_side,cell_x+9)):
            for iz in range(max(0,cell_z-8), min(self.cells_per_side,cell_z+9)):
                for building in self.buildings_by_cell.get((ix,iz), ()):
                    p = project(building[0],building[1])
                    if p and -w < p[0] < 2*w and horizon_y-350 < p[1] < h+350:
                        nearby.append((p[2],building))
        for _forward, building in sorted(nearby,key=lambda item:item[0],reverse=True):
            self._draw_building(surface,project,transform,building,altitude)
        for previous, current, impact, missile_heading in shots or ():
            previous_projected = project(*previous)
            current_projected = project(*current)
            if current_projected is None:
                continue
            target = transform(current_projected[0], current_projected[1])
            if previous_projected is None:
                start = (center_x, horizon_y)
            else:
                start = transform(previous_projected[0], previous_projected[1])
            dx, dy = target[0] - start[0], target[1] - start[1]
            length = math.hypot(dx, dy)
            if length < 0.5:
                dx, dy = math.sin(missile_heading), -math.cos(missile_heading)
                length = math.hypot(dx, dy)
            ux, uy = dx / length, dy / length
            side_x, side_y = -uy, ux
            nose = (target[0] + ux * 7, target[1] + uy * 7)
            tail = (target[0] - ux * 6, target[1] - uy * 6)
            body = [
                nose,
                (target[0] + ux * 2 + side_x * 2.2, target[1] + uy * 2 + side_y * 2.2),
                (tail[0] + side_x * 1.7, tail[1] + side_y * 1.7),
                (tail[0] - side_x * 1.7, tail[1] - side_y * 1.7),
                (target[0] + ux * 2 - side_x * 2.2, target[1] + uy * 2 - side_y * 2.2),
            ]
            to_pixel = lambda point: (round(point[0]), round(point[1]))
            pygame.draw.polygon(surface, (155, 255, 190), [to_pixel(point) for point in body])
            pygame.draw.lines(surface, GREEN, True, [to_pixel(point) for point in body], 1)
            fin_root = (target[0] - ux * 4, target[1] - uy * 4)
            fin_tip = (target[0] - ux * 10, target[1] - uy * 10)
            fin_a = (fin_root[0] + side_x * 5, fin_root[1] + side_y * 5)
            fin_b = (fin_root[0] - side_x * 5, fin_root[1] - side_y * 5)
            pygame.draw.polygon(surface, GREEN, [to_pixel(point) for point in (fin_root, fin_a, fin_tip, fin_b)])
            flame_end = (target[0] - ux * 13, target[1] - uy * 13)
            pygame.draw.line(surface, (255, 155, 45), to_pixel(fin_tip), to_pixel(flame_end), 2)
            if impact:
                pygame.draw.circle(surface, GREEN, target, 7, 1)

    def draw_minimap(self, surface, map_x, map_z, heading, rect):
        """Draw all 5 km of the bounded map, clusters, towers, and aircraft."""
        surface.fill((0,12,4),rect)
        pygame.draw.rect(surface,GREEN,rect,1)
        old_clip = surface.get_clip()
        surface.set_clip(rect)
        scale = rect.width/self.map_size
        def point(x,z):
            return (int(rect.left+x*scale), int(rect.bottom-z*scale))
        for i in range(0,self.cells_per_side+1,4):
            m = min(i*self.CELL_SIZE,self.map_size)
            x,_ = point(m,0)
            _,y = point(0,m)
            pygame.draw.line(surface,DIM_GREEN,(x,rect.top),(x,rect.bottom),1)
            pygame.draw.line(surface,DIM_GREEN,(rect.left,y),(rect.right,y),1)
        for cx,cz,radius in self.clusters:
            px,py = point(cx,cz)
            pygame.draw.circle(surface,DIM_GREEN, (px,py), max(2,int(radius*scale)),1)
        for buildings in self.buildings_by_cell.values():
            for bx,bz,bw,bd,_height,is_tower,is_triangle in buildings:
                px,py = point(bx,bz)
                color = GREEN if is_tower else DIM_GREEN
                if is_tower:
                    pygame.draw.polygon(surface,color,
                        [(px,py-4),(px-4,py+3),(px+4,py+3)])
                elif is_triangle:
                    radius = max(2,int(max(bw,bd)*scale/2))
                    pygame.draw.polygon(surface,color,
                        [(px,py-radius),(px-radius,py+radius),(px+radius,py+radius)])
                else:
                    pygame.draw.rect(surface,color,(px-1,py-1,2,2))
        px,py = point(map_x,map_z)
        angle = math.radians(heading)
        forward = (math.sin(angle),-math.cos(angle))
        side = (math.cos(angle),math.sin(angle))
        tip = (int(px+forward[0]*7),int(py+forward[1]*7))
        base = (int(px-forward[0]*4),int(py-forward[1]*4))
        pygame.draw.polygon(surface,GREEN,[tip,
            (int(base[0]+side[0]*3),int(base[1]+side[1]*3)),
            (int(base[0]-side[0]*3),int(base[1]-side[1]*3))])
        surface.set_clip(old_clip)
