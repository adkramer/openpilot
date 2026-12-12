"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import time
from types import SimpleNamespace
from unittest import mock

import raylib_nb as rl
from opendbc.car import structs

from openpilot.cereal import messaging
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.car.helpers import convert_to_capnp
from openpilot.selfdrive.ui.sunnypilot.mici.onroad import hud_renderer
from openpilot.selfdrive.ui.ui_state import ui_state


class FakeSM:
  def __init__(self, confirmed=True, age=0.0, valid=True, has_field=True):
    self.recv_time = {"carStateSP": time.monotonic() - age}
    self.valid = {"carStateSP": valid}
    message = messaging.new_message("carStateSP", valid=valid)
    message.carStateSP = convert_to_capnp(structs.CarStateSP(commaSteeringConfirmed=confirmed))
    self._car_state_sp = message.as_reader().carStateSP if has_field else SimpleNamespace()

  def __getitem__(self, service):
    assert service == "carStateSP"
    return self._car_state_sp


class TestMiciCommaSteering(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    self.renderer = object.__new__(hud_renderer.HudRendererSP)
    self.renderer._comma_steering_confirmed = False

  def _update(self, sm, started=True, received=True):
    with mock.patch.object(ui_state, "sm", sm), \
         mock.patch.object(ui_state, "started", started), \
         mock.patch.object(ui_state, "received_since_started", lambda _service: received):
      self.renderer._update_comma_steering()
    return self.renderer._comma_steering_confirmed

  def test_recent_valid_confirmation_shows(self):
    assert self._update(FakeSM(confirmed=True))

  def test_unconfirmed_is_dark(self):
    assert not self._update(FakeSM(confirmed=False))

  def test_missing_field_is_dark(self):
    assert not self._update(FakeSM(confirmed=True, has_field=False))

  def test_stale_message_is_dark(self):
    assert not self._update(FakeSM(confirmed=True, age=hud_renderer.COMMA_STEERING_TIMEOUT + 0.05))

  def test_invalid_message_is_dark(self):
    assert not self._update(FakeSM(confirmed=True, valid=False))

  def test_offroad_is_dark(self):
    assert not self._update(FakeSM(confirmed=True), started=False)

  def test_without_message_this_drive_is_dark(self):
    assert not self._update(FakeSM(confirmed=True), received=False)

  def test_alert_hides_confirmed_badge(self):
    assert self._update(FakeSM(confirmed=True))
    self.renderer.set_can_draw_top_icons(False)
    with mock.patch.object(hud_renderer.rl, "draw_text_ex") as draw:
      self.renderer._render_comma_steering(rl.Rectangle(0, 0, 460, 240))
    draw.assert_not_called()
