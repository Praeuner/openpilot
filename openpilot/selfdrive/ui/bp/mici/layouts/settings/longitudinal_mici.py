"""BluePilot MICI: longitudinal tuning panel, with EV-specific options grayed out where the vehicle can't use them."""

from collections.abc import Callable

from openpilot.selfdrive.ui.bp.lib.vehicle_support import ev_decel_supported, regen_supported
from openpilot.selfdrive.ui.bp.mici.widgets.button_bp import BigParamControlBP
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets.scroller import NavScroller


class LongitudinalLayoutMici(NavScroller):
  def __init__(self, back_callback: Callable[[], None] | None = None):
    super().__init__()
    if back_callback is not None:
      self.set_back_callback(back_callback)

    self.disable_BP_long = BigParamControlBP("Bypass BP Longitudinal Control", "disable_BP_long_UI")
    self.disable_downhill_comp = BigParamControlBP("Disable Downhill Compensation", "disable_downhill_comp_UI")
    self.regen_blend = BigParamControlBP("Regen Coasting (Stock-Like Decel Experimental)", "BPLongRegenBlend")
    self.ev_decel = BigParamControlBP("Hybrid/EV Deceleration (Experimental)", "BPLongEVDecel")
    self._regen_supported = True
    self._ev_decel_supported = True
    self.regen_blend.set_enabled(lambda: self._regen_supported)
    self.ev_decel.set_enabled(lambda: self._ev_decel_supported)

    self._scroller.add_widgets([
      self.disable_BP_long,
      self.disable_downhill_comp,
      self.regen_blend,
      self.ev_decel,
    ])

    self._refresh_toggles = (
      ("disable_BP_long_UI", self.disable_BP_long),
      ("disable_downhill_comp_UI", self.disable_downhill_comp),
      ("BPLongRegenBlend", self.regen_blend),
      ("BPLongEVDecel", self.ev_decel),
    )

    ui_state.add_offroad_transition_callback(self._update_toggles)

  def show_event(self):
    super().show_event()
    self._update_toggles()

  def _update_toggles(self):
    ui_state.update_params()
    self._regen_supported = regen_supported(ui_state.CP)
    self._ev_decel_supported = ev_decel_supported(ui_state.CP)
    self.regen_blend.set_value("" if self._regen_supported else tr("not supported on this vehicle"))
    self.ev_decel.set_value("" if self._ev_decel_supported else tr("not supported on this vehicle"))
    for key, item in self._refresh_toggles:
      item.set_checked(ui_state.params.get_bool(key))
