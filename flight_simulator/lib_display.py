"""Pygame HUD and vector cockpit display."""
import math
import pygame
import time
from lib_scene import Scene, GREEN, DIM_GREEN

class Display:
    def __init__(self, config):
        pygame.init()
        pygame.display.set_caption("Raspberry Pi Flight Simulator")
        self.screen = pygame.display.set_mode((config.screen_width, config.screen_height))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("monospace", 20)
        self.small = pygame.font.SysFont("monospace", 16)
        self.scene = Scene(config.screen_width, config.screen_height, config.map_size)
        self.config = config
        self.crash_font = pygame.font.SysFont("monospace", 72, bold=True)
        self._crash_started_at = None
        self._invert_translation = bytes.maketrans(bytes(range(256)), bytes(255-i for i in range(256)))

    def _text(self, text, pos, font=None, color=GREEN):
        self.screen.blit((font or self.font).render(text, True, color), pos)

    def _draw_minimap(self, state):
        """Show the complete bounded 5 km city map and aircraft position."""
        w = self.config.screen_width
        panel = pygame.Rect(w-198, 10, 190, 196)
        pygame.draw.rect(self.screen, (0, 8, 3), panel)
        pygame.draw.rect(self.screen, GREEN, panel, 1)
        self._text("FULL MAP 5 x 5 km", (panel.x+7, panel.y+3), self.small)
        size = 154
        map_rect = pygame.Rect(panel.centerx-size//2, panel.y+22, size, size)
        self.scene.draw_minimap(self.screen, state.map_x, state.map_z,
                                state.heading, map_rect)
        self._text(f"X{state.map_x:04.0f} Z{state.map_z:04.0f}",
                   (panel.x+30, panel.bottom-18), self.small)

    def _invert_screen(self):
        raw = pygame.image.tostring(self.screen, "RGB")
        inverted = raw.translate(self._invert_translation)
        flipped = pygame.image.fromstring(inverted, self.screen.get_size(), "RGB")
        self.screen.blit(flipped, (0,0))

    def draw(self, state, roll_input=0.0, pitch_input=0.0, message=None, shots=None):
        if not state.crashed:
            self._crash_started_at = None
        self.scene.draw(self.screen, state.bank, state.pitch, state.heading,
                        state.map_x, state.map_z, state.altitude, shots=shots)
        w, h = self.config.screen_width, self.config.screen_height
        # Flight path marker and simple pitch ladder.
        cx, cy = w // 2, h // 2
        pygame.draw.line(self.screen, GREEN, (cx-26, cy), (cx-8, cy), 2)
        pygame.draw.line(self.screen, GREEN, (cx+8, cy), (cx+26, cy), 2)
        pygame.draw.line(self.screen, GREEN, (cx, cy-10), (cx, cy+10), 1)
        # Top-center attitude meters: bank dial on the left, pitch scale on the right.
        bank_cx, meter_y = cx - 76, 74
        pygame.draw.arc(self.screen, DIM_GREEN,
                        (bank_cx-52, meter_y-36, 104, 72), math.pi, 2.0*math.pi, 1)
        for deg in (-45, -30, -15, 0, 15, 30, 45):
            angle = math.radians(deg - 90)
            x1 = bank_cx + int(44*math.cos(angle))
            y1 = meter_y + int(29*math.sin(angle))
            x2 = bank_cx + int(51*math.cos(angle))
            y2 = meter_y + int(34*math.sin(angle))
            pygame.draw.line(self.screen, GREEN, (x1,y1), (x2,y2), 1)
        bank = max(-45.0, min(45.0, state.bank))
        needle_angle = math.radians(bank - 90.0)
        bank_tip = (bank_cx + int(37*math.cos(needle_angle)),
                    meter_y + int(25*math.sin(needle_angle)))
        pygame.draw.line(self.screen, GREEN, (bank_cx,meter_y), bank_tip, 3)
        pygame.draw.circle(self.screen, GREEN, (bank_cx,meter_y), 3)
        self._text(f"BANK {state.bank:+.0f} deg", (bank_cx-43, 111), self.small)

        pitch_cx = cx + 76
        pitch_y = meter_y
        pitch_left, pitch_right = pitch_cx-51, pitch_cx+51
        pygame.draw.line(self.screen, DIM_GREEN, (pitch_left,pitch_y),
                         (pitch_right,pitch_y), 1)
        for deg in (-25, -10, 0, 10, 25):
            x = pitch_cx + int(deg / 25.0 * 51)
            mark = 7 if deg == 0 else 4
            pygame.draw.line(self.screen, GREEN, (x,pitch_y-mark),
                             (x,pitch_y+mark), 1)
        pitch = max(-25.0, min(25.0, state.pitch))
        marker_x = pitch_cx + int(pitch / 25.0 * 51)
        pygame.draw.polygon(self.screen, GREEN,
                            [(marker_x,pitch_y-8),(marker_x-5,pitch_y-16),
                             (marker_x+5,pitch_y-16)])
        self._text(f"PITCH {state.pitch:+.0f} deg", (pitch_cx-45,111), self.small)
        self._text("VECTOR FLIGHT", (20, 18))
        self._text(f"ALT   {state.altitude:7.1f} m", (20, 52))
        shown_speed = state.speed * self.config.map_speed_factor
        self._text(f"SPD   {shown_speed:7.1f} m/s", (20, 71))
        self._text(f"HDG   {state.heading:7.1f} deg", (20, 90))
        self._text(f"BANK  {state.bank:+7.1f} deg", (20, 109))
        self._text(f"PITCH {state.pitch:+7.1f} deg", (20, 128))
        self._draw_minimap(state)
        self._text("SPACE: start/pause | GPIO 6: missile | arrows: speed | ESC: quit", (20, h-30), self.small, DIM_GREEN)
        if state.crashed:
            if self._crash_started_at is None:
                self._crash_started_at = time.monotonic()
            flash_phase = int((time.monotonic()-self._crash_started_at) / 0.20)
            if flash_phase < 6 and flash_phase % 2 == 0:
                self._invert_screen()
            title = self.crash_font.render("CRASH", True, GREEN)
            reason = self.small.render(state.crash_reason or "IMPACT", True, GREEN)
            prompt = self.small.render("PRESS SPACE TO RESTART", True, GREEN)
            self.screen.blit(title, title.get_rect(center=(cx, cy+10)))
            self.screen.blit(reason, reason.get_rect(center=(cx, cy+65)))
            self.screen.blit(prompt, prompt.get_rect(center=(cx, cy+100)))
        elif message:
            self._crash_started_at = None
            label = self.font.render(message, True, GREEN)
            self.screen.blit(label, label.get_rect(center=(cx, h-100)))
        elif not state.running:
            label = self.font.render("PAUSED - press SPACE to fly", True, GREEN)
            self.screen.blit(label, label.get_rect(center=(cx, h-100)))
        pygame.display.flip()

    def close(self):
        pygame.quit()
