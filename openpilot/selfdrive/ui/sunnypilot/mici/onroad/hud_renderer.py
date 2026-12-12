"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import time

import raylib_nb as rl

from openpilot.selfdrive.ui.mici.onroad.hud_renderer import HudRenderer
from openpilot.selfdrive.ui.sunnypilot.onroad.blind_spot_indicators import BlindSpotIndicators
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.text_measure import measure_text_cached

COMMA_STEERING_LABEL = "COMMA STEERING"
COMMA_STEERING_NARROW_LABEL = "COMMA\nSTEERING"
COMMA_STEERING_TIMEOUT = 0.15  # s, carStateSP publishes at 100 Hz
COMMA_STEERING_FONT_SIZE = 20
COMMA_STEERING_MARGIN = 12
COMMA_STEERING_PADDING_X = 10
COMMA_STEERING_PADDING_Y = 5
COMMA_STEERING_BG = rl.Color(122, 62, 205, 230)
COMMA_STEERING_FG = rl.Color(255, 255, 255, 240)


class HudRendererSP(HudRenderer):
  def __init__(self):
    super().__init__()
    self.blind_spot_indicators = BlindSpotIndicators()
    self._sp_engaged: bool = False
    self._comma_steering_confirmed: bool = False

  def _update_state(self) -> None:
    super()._update_state()
    self.blind_spot_indicators.update()

    sp_engaged = ui_state.engaged
    if sp_engaged != self._sp_engaged:
      self._chestnut_fade_time = rl.get_time() if sp_engaged else 0
    self._sp_engaged = sp_engaged

    self._update_comma_steering()

  def _update_comma_steering(self) -> None:
    """Only a valid, recent carStateSP confirmation from this drive lights the badge."""
    sm = ui_state.sm
    car_state_sp = sm["carStateSP"]
    age = time.monotonic() - sm.recv_time["carStateSP"]
    self._comma_steering_confirmed = bool(
      ui_state.started
      and ui_state.received_since_started("carStateSP")
      and sm.valid["carStateSP"]
      and 0.0 <= age <= COMMA_STEERING_TIMEOUT
      and getattr(car_state_sp, "commaSteeringConfirmed", False)
    )

  def _render(self, rect: rl.Rectangle) -> None:
    super()._render(rect)
    self.blind_spot_indicators.render(rect)
    self._render_comma_steering(rect)

  def _render_comma_steering(self, rect: rl.Rectangle) -> None:
    if not (self._comma_steering_confirmed and self._can_draw_top_icons):
      return

    # With navigation open the camera view is narrow. Place the wrapped label below the speed digits.
    narrow = rect.width < 400
    label = COMMA_STEERING_NARROW_LABEL if narrow else COMMA_STEERING_LABEL
    text_size = measure_text_cached(self._font_semi_bold, label, COMMA_STEERING_FONT_SIZE)
    pill = rl.Rectangle(
      rect.x + rect.width - text_size.x - 2 * COMMA_STEERING_PADDING_X - COMMA_STEERING_MARGIN,
      rect.y + (104 if narrow else COMMA_STEERING_MARGIN),
      text_size.x + 2 * COMMA_STEERING_PADDING_X,
      text_size.y + 2 * COMMA_STEERING_PADDING_Y,
    )
    rl.draw_rectangle_rounded(pill, 0.5, 8, COMMA_STEERING_BG)
    rl.draw_text_ex(
      self._font_semi_bold,
      label,
      rl.Vector2(pill.x + COMMA_STEERING_PADDING_X, pill.y + (pill.height - text_size.y) / 2),
      COMMA_STEERING_FONT_SIZE,
      0,
      COMMA_STEERING_FG,
    )
