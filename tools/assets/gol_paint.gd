extends RefCounted
## Offline side projection in metres on the body mesh, whose origin sits 0.41 m above ground.

const WIDTH := 768
const HEIGHT := 128
const LOW := -0.245
const HIGH := 0.28
const LENGTH := 3.96
# In the packed green channel the clean panel is encoded as 127 / 255.
const CLEAN_ROUGHNESS_SAMPLE := 127.0 / 255.0

static func dust(z: float, y: float, noise: FastNoiseLite) -> float:
	# Deposits gather a little higher at the wheel openings and behind the front tyre.
	var patch := noise.get_noise_2d(z * 7.0, y * 17.0)
	var grit := noise.get_noise_2d(z * 119.0, y * 165.0)
	var sill := 1.0 - smoothstep(-0.144, 0.066 + 0.047 * patch, y)
	var radius := Vector2(absf(z) - 1.179, y + 0.126).length()
	var lip := 1.0 - smoothstep(0.307, 0.443, radius)
	var spray := exp(-pow((z + 0.65) / 0.29, 2)) * (1.0 - smoothstep(-0.14, -0.015, y))
	return clampf((0.78 * sill + 0.60 * lip + 0.25 * spray) * (0.74 + 0.82 * patch + 0.44 * grit), 0.0, 1.0)

static func bake(arrays: Array, enamel: StandardMaterial3D) -> void:
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv := PackedVector2Array()
	uv.resize(positions.size())
	for i in positions.size():
		var p := positions[i]
		var v := clampf(inverse_lerp(LOW, HIGH, p.y), 0.005, 0.995)
		if absf(p.x) < 0.60:
			v = 0.995
		uv[i] = Vector2(p.z / LENGTH + 0.5, v)
	arrays[Mesh.ARRAY_TEX_UV] = uv

	var noise := FastNoiseLite.new()
	noise.seed = 2604
	noise.frequency = 1.0
	noise.fractal_octaves = 3
	var pigment := enamel.albedo_color.srgb_to_linear()
	var soil := Color("877965").srgb_to_linear()
	var albedo := Image.create_empty(WIDTH, HEIGHT, false, Image.FORMAT_RGB8)
	var rough := Image.create_empty(WIDTH, HEIGHT, false, Image.FORMAT_L8)
	for row in HEIGHT:
		var y := lerpf(LOW, HIGH, (row + 0.5) / HEIGHT)
		for col in WIDTH:
			var z := ((col + 0.5) / WIDTH - 0.5) * LENGTH
			var density := dust(z, y, noise)
			albedo.set_pixel(col, row, pigment.lerp(soil, 0.31 * density).linear_to_srgb())
			var level := 0.5 + 0.48 * density
			rough.set_pixel(col, row, Color(level, level, level))
	enamel.albedo_color = Color.WHITE
	enamel.albedo_texture = ImageTexture.create_from_image(albedo)
	enamel.roughness /= CLEAN_ROUGHNESS_SAMPLE
	enamel.roughness_texture = ImageTexture.create_from_image(rough)
	enamel.texture_repeat = false

static func clearcoat(material: Dictionary) -> Dictionary:
	return {"KHR_materials_clearcoat": {
		"clearcoatFactor": 1.0, "clearcoatRoughnessFactor": 0.13 / CLEAN_ROUGHNESS_SAMPLE,
		"clearcoatRoughnessTexture": material.pbrMetallicRoughness.metallicRoughnessTexture}}
