# test view: --arg zoom=sgt|kid keeps the camera where it is and only zooms in on that face (for stills)
if a.get("zoom"):
    _H, _r = (SGT, sgt) if a.get("zoom") == "sgt" else (KID, kid); _c = cam; _c.data.shift_x = _c.data.shift_y = 0; _K = []
    for _f in range(1, sc.frame_end + 1):
        sc.frame_set(_f); _m = _r.matrix_world @ _H.arm.pose.bones["head"].matrix; _p = _m @ Vector((0, .10 * _H.scale * (_H.height / 1.75), .03)); _K.append((_f, _c.matrix_world.translation.copy(), _p))
    _c.animation_data_clear(); _c.data.animation_data_clear(); _c.rotation_mode = "XYZ"
    for _f, _l, _p in _K:
        _d = _p - _l; _c.location = _l; _c.rotation_euler = _d.to_track_quat("-Z", "Y").to_euler(); _c.data.lens = _c.data.sensor_width * _d.length / a.get("zw", .42, float); _c.keyframe_insert("location", frame=_f); _c.keyframe_insert("rotation_euler", frame=_f); _c.data.keyframe_insert("lens", frame=_f)
