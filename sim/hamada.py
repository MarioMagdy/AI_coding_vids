"""Hamada's body. An egg with big eyes, short legs, huge feet and noodle arms.

Everything he does comes from six motors in his legs. The arms have no motors:
they flap because physics makes them flap.
"""
import mujoco

STAND_Z = 0.56  # height of the body centre when standing


def leg(side, y):
    return f"""
      <body name="thigh_{side}" pos="0 {y} -0.20">
        <joint name="hip_roll_{side}" axis="1 0 0" range="-25 25"/>
        <joint name="hip_pitch_{side}" axis="0 1 0" range="-65 65"/>
        <geom type="capsule" fromto="0 0 0 0 0 -0.14" size="0.045" mass="0.5"/>
        <body name="foot_{side}" pos="0 0 -0.27">
          <joint name="ankle_{side}" axis="0 1 0" range="-45 45"/>
          <geom type="capsule" fromto="0 0 0.10 0 0 0" size="0.035" mass="0.2"/>
          <geom name="sole_{side}" type="box" pos="0.045 0 -0.055" size="0.13 0.07 0.022"
                mass="0.35" friction="1.1 0.02 0.002" contype="1" conaffinity="1"/>
        </body>
      </body>"""


def arm(side, y):
    s = 1 if y > 0 else -1
    return f"""
      <body name="arm_{side}" pos="0 {y} 0.10">
        <joint name="sh_roll_{side}" axis="1 0 0" stiffness="0.22" damping="0.03" armature="0.002" springref="0"/>
        <joint name="sh_pitch_{side}" axis="0 1 0" stiffness="0.10" damping="0.022" armature="0.002"/>
        <geom type="capsule" fromto="0 0 0 0 {0.07*s} -0.15" size="0.03" mass="0.12"/>
        <body name="fore_{side}" pos="0 {0.07*s} -0.15">
          <joint name="elbow_{side}" axis="0 1 0" stiffness="0.12" damping="0.014" armature="0.002"/>
          <geom type="capsule" fromto="0 0 0 0.02 {0.02*s} -0.13" size="0.028" mass="0.10"/>
        </body>
      </body>"""


def xml(extra_bodies="", arms_collide=False):
    motors = "".join(
        f'<position joint="{j}_{s}" kp="{kp}" dampratio="0.8" ctrlrange="{lo} {hi}" forcerange="-{f} {f}"/>'
        for s in "lr"
        for j, kp, lo, hi, f in (
            ("hip_roll", 45, -0.44, 0.44, 28),
            ("hip_pitch", 45, -1.1, 1.1, 28),
            ("ankle", 25, -0.78, 0.78, 16),
        )
    )
    return f"""
<mujoco model="hamada">
  <option timestep="0.005" integrator="implicitfast" iterations="4" ls_iterations="8"/>
  <compiler angle="degree" autolimits="true"/>
  <default>
    <joint damping="0.4" armature="0.01"/>
    <geom contype="0" conaffinity="0" condim="3" solref="0.01 1"/>
  </default>
  <worldbody>
    <geom name="floor" type="plane" size="100 100 1" contype="1" conaffinity="1" friction="1.1 0.02 0.002"/>
    <body name="torso" pos="0 0 {STAND_Z}">
      <freejoint name="root"/>
      <geom name="belly" type="ellipsoid" size="0.21 0.23 0.29" mass="5.5" pos="0 0 0.02" contype="1" conaffinity="1"/>
      {leg("l", 0.10)}{leg("r", -0.10)}{arm("l", 0.21)}{arm("r", -0.21)}
    </body>
    {extra_bodies}
  </worldbody>
  <actuator>{motors}</actuator>
</mujoco>"""


def model():
    return mujoco.MjModel.from_xml_string(xml())
