extends RefCounted
## Re-form the stamped section of the steel wheel around the original hub and rim.

# Source and target radii at the two ends of the pressing and its rolled aperture.
const SOURCE_RADII := [0.074, 0.1062, 0.1358, 0.154]
const TARGET_RADII := [0.074, 0.117, 0.141, 0.154]
const SOURCE_PITCH := TAU / 6.0
const TARGET_PITCH := TAU / 9.0

static func stamp_vertex(surface: SurfaceTool, point: Vector3, normal: Vector3, color: Color, slot: int) -> void:
	var radius := Vector2(point.x, point.z).length()
	var segment := 0 if radius < SOURCE_RADII[1] else (1 if radius < SOURCE_RADII[2] else 2)
	var radial_scale: float = (TARGET_RADII[segment+1] - TARGET_RADII[segment]) / (SOURCE_RADII[segment+1] - SOURCE_RADII[segment])
	var new_radius: float = TARGET_RADII[segment] + (radius - SOURCE_RADII[segment]) * radial_scale
	var angle := atan2(point.z, point.x)
	var turn := (slot + angle / SOURCE_PITCH) * TARGET_PITCH
	var radial := Vector3(cos(angle), 0, sin(angle))
	var tangent := Vector3(-radial.z, 0, radial.x)
	var new_radial := Vector3(cos(turn), 0, sin(turn))
	var new_tangent := Vector3(-new_radial.z, 0, new_radial.x)
	# Normals transform with the inverse transpose of the two stretches.
	var tangential_scale := (new_radius / radius) * (TARGET_PITCH / SOURCE_PITCH)
	var new_normal := (new_radial * normal.dot(radial) / radial_scale
		+ Vector3.UP * normal.y + new_tangent * normal.dot(tangent) / tangential_scale).normalized()
	surface.set_color(color)
	surface.set_normal(new_normal)
	surface.add_vertex(new_radial * new_radius + Vector3.UP * point.y)

static func stamped_disc(arrays: Array) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(0, indices.size(), 3):
		var a := points[indices[k]]
		var b := points[indices[k+1]]
		var c := points[indices[k+2]]
		# Rolled rim, beads, four wheel bolts and balance weight lie outside
		# this annulus. Both faces of the original pressing share its radii.
		var within_disc := true
		for p: Vector3 in [a, b, c]:
			var radius := Vector2(p.x, p.z).length()
			if radius < SOURCE_RADII[0] - 0.00001 or radius > SOURCE_RADII[3] + 0.00001:
				within_disc = false
				break
		if within_disc:
			var center := a + b + c
			var angle := atan2(center.z, center.x)
			if angle < 0.0 or angle >= SOURCE_PITCH:
				continue
			for slot in 9:
				for i in 3:
					var j := indices[k+i]
					stamp_vertex(surface, points[j], normals[j], colors[j], slot)
		else:
			for i in 3:
				var j := indices[k+i]
				surface.set_color(colors[j])
				surface.set_normal(normals[j])
				surface.add_vertex(points[j])
	surface.index()
	return surface.commit_to_arrays()
