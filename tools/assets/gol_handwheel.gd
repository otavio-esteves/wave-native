extends RefCounted

# The wheel's relief source stores tangent-space normals in RGB and the
# roughness of the moulded grip in alpha. glTF packs roughness into G.
static func apply_finish(wheel: ArrayMesh) -> void:
	for i in wheel.get_surface_count():
		var material := wheel.surface_get_material(i) as StandardMaterial3D
		if material.resource_name == "Hatch1000_grip":
			material.roughness = 1.0
			material.roughness_texture = material.normal_texture
			material.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_ALPHA
			material.normal_scale = 0.90
			material.uv1_scale = Vector3(0.5, 0.5, 1.0)
			material.albedo_color = Color("edece9")
