extends RefCounted
## Daylight appearance of unlit automotive optics.

static func reflector(source: Texture2D) -> Texture2D:
	var pixels := source.get_image()
	pixels.convert(Image.FORMAT_RGB8)
	var bytes := pixels.get_data()
	var transfer := PackedByteArray()
	transfer.resize(256)
	for value in 256:
		# Retain the reflector facets without baking the darkness of the
		# photograph into the aluminium a second time under the yard light.
		var level := pow(float(value) / 255.0, 1.7)
		transfer[value] = roundi(255.0 * pow(0.32 + 0.68 * level, 1.0 / 2.2))
	for i in bytes.size():
		bytes[i] = transfer[bytes[i]]
	return ImageTexture.create_from_image(Image.create_from_data(pixels.get_width(), pixels.get_height(), false, Image.FORMAT_RGB8, bytes))

static func colored_lens(source: Texture2D, amber: bool) -> Texture2D:
	var photo := source.get_image()
	photo.resize(384, 192, Image.INTERPOLATE_LANCZOS)
	var diffuse := photo.duplicate() as Image
	diffuse.resize(16, 12, Image.INTERPOLATE_LANCZOS)
	diffuse.resize(384, 192, Image.INTERPOLATE_CUBIC)
	var dye := Color("ef9636") if amber else Color("cc2326")
	var stamped := Image.create_empty(384, 192, false, Image.FORMAT_RGB8)
	for y in stamped.get_height():
		for x in stamped.get_width():
			var facet := photo.get_pixel(x, y)
			var chamber := diffuse.get_pixel(x, y)
			var light := 0.28 * chamber.r + 0.16 * chamber.g + 0.56 * facet.r
			stamped.set_pixel(x, y, (dye * (0.66 + 0.42 * light)).lerp(facet, 0.36))
	return ImageTexture.create_from_image(stamped)

# The production mould curves around the quarter panel in three pressed pieces.
# Each piece has its own rounded boundary and an optical pattern inside the rim.
const TILE_W := 256
const TILE_H := 128
const REAR_CELLS := {
	"Hatch1000_turn_lamp": "RearIndicators",
	"Hatch1000_tail_lamp": "BrakeLamps",
	"Hatch1000_reverse_lamp": "ReverseLamps",
	"Hatch1000_reflex_lens": "RearRetroreflectors"
}

static func optical_material(name: String, tiles: int) -> StandardMaterial3D:
	var amber := name == "RearIndicators"
	var clear := name == "ReverseLamps"
	var reflex := name == "RearRetroreflectors"
	var emitting := clear or name == "BrakeLamps"
	var dye := Color("e39831") if amber else (Color("cbd0c8") if clear else Color("bc221b"))
	var width := TILE_W * tiles
	var color := Image.create_empty(width, TILE_H, false, Image.FORMAT_RGB8)
	var relief := Image.create_empty(width, TILE_H, false, Image.FORMAT_RGB8)
	var lamp := Image.create_empty(width, TILE_H, false, Image.FORMAT_RGB8) if emitting else null
	for row in TILE_H:
		var v := (row + 0.5) / TILE_H
		for col in width:
			var tile := col / TILE_W
			var u := (col % TILE_W + 0.5) / TILE_W
			var coords := Vector2(u - 0.5, v - 0.51)
			var edge := minf(minf(u, 1.0-u) * (1.85 if tiles > 1 and tile == 0 else 1.0), minf(v, 1.0-v))
			var gasket := smoothstep(0.003, 0.025, edge)
			var rim := exp(-pow((edge - 0.047) / 0.017, 2))
			var field := smoothstep(0.074, 0.092, edge)
			var groove := exp(-pow((edge - 0.071) / 0.008, 2))
			# The filament sits in a curved, fluted aluminium reflector. The outer
			# pieces have shallow linear prisms, the passive red cell has trihedrons.
			var flutes := 45 if tiles > 1 and tile == 0 else 24
			# Small rectangular lenslets in the centre, with uninterrupted vertical
			# flutes on the outside shoulders. The boundary is a double moulded bead.
			var lenslets := (1.0 - smoothstep(0.25, 0.42, absf(coords.x))) * field
			var gx := u * flutes
			var gy := v * (25 if reflex else 18)
			var sx := sin(TAU * gx)
			var sy := sin(TAU * gy)
			var radius := (coords * Vector2(1.48, 1.0)).length()
			var bowl := exp(-4.5 * radius * radius)
			var center := exp(-37.0 * radius * radius)
			var facets := 0.5 + 0.5 * cos(TAU * gx) * lerpf(1.0, cos(TAU * gy), lenslets)
			if reflex:
				facets = 0.5 + 0.5 * cos(TAU * (gx+gy)) * cos(TAU * (gx-gy))
			var shoulder := exp(-pow((radius-0.34) / 0.11, 2))
			var shade := 0.57 + 0.15*bowl + 0.05*shoulder + 0.12*facets*field + 0.23*rim - 0.11*groove + 0.08*field
			if clear:
				shade += 0.12 * center
			var inner := dye * shade
			color.set_pixel(col, row, Color("2a1f1d").lerp(inner, gasket))
			var normal := Vector3((0.23*sx*field + 0.32*coords.x)*gasket, (0.17*sy*lenslets + 0.36*coords.y)*gasket, 1).normalized()
			relief.set_pixel(col, row, Color(0.5+0.5*normal.x, 0.5+0.5*normal.y, 0.5+0.5*normal.z))
			if emitting:
				var power := clampf((0.12 + 0.32*bowl + 0.49*center + 0.12*shoulder) * (0.84 + 0.16*facets) * gasket, 0, 1)
				if tile != 0:
					power *= 0.075
				var light_color := Color("fff2d8") if clear else Color("ff3013")
				lamp.set_pixel(col, row, (light_color.srgb_to_linear() * power).linear_to_srgb())
	var mat := StandardMaterial3D.new()
	mat.resource_name = name + " reflector"
	mat.texture_repeat = false
	mat.albedo_texture = ImageTexture.create_from_image(color)
	mat.roughness = 0.235
	mat.metallic = 0.31 if clear else 0.13
	mat.normal_enabled = true
	mat.normal_texture = ImageTexture.create_from_image(relief)
	mat.normal_scale = 0.72
	if emitting:
		mat.emission_enabled = true
		mat.emission = Color.WHITE
		mat.emission_texture = ImageTexture.create_from_image(lamp)
		mat.emission_energy_multiplier = 0
	return mat

static func mount_rear(chassis: Node3D, shell: ArrayMesh, source: Material, arrays: Array) -> bool:
	var name: String = REAR_CELLS.get(source.resource_name, "")
	if name.is_empty():
		return false
	var tiles := 3 if name in ["RearIndicators","BrakeLamps"] else 1
	var back := SurfaceTool.new()
	var cover := SurfaceTool.new()
	back.begin(Mesh.PRIMITIVE_TRIANGLES)
	cover.begin(Mesh.PRIMITIVE_TRIANGLES)
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var original_uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var front := PackedInt32Array()
	for k in range(0, indices.size(), 3):
		var tri := indices.slice(k, k+3)
		if positions[tri[0]].z < 0:
			front.append_array(tri)
			continue
		var center := (positions[tri[0]] + positions[tri[1]] + positions[tri[2]]) / 3.0
		var tile := 0
		if tiles == 3:
			if center.z < 1.8008:
				tile = 2
			elif absf(center.x) > (0.644 if name == "RearIndicators" else 0.6476):
				tile = 1
		for i in tri:
			var uv := original_uv[i]
			if tile == 1:
				uv.x = inverse_lerp(0.014, 0.46, uv.x)
			elif name == "RearRetroreflectors":
				uv.x = inverse_lerp(0.012, 0.158, uv.x)
			uv = uv.clamp(Vector2.ZERO, Vector2.ONE)
			var recess := -0.0005 if tile != 0 else 0.0035 * sin(PI * uv.x) * sin(PI * uv.y)
			var atlas := Vector2((tile + lerpf(0.002,0.998,uv.x)) / tiles, lerpf(0.004,0.996,uv.y))
			back.set_normal(normals[i])
			back.set_uv(atlas)
			back.add_vertex(positions[i] - normals[i] * recess)
			cover.set_normal(normals[i])
			cover.add_vertex(positions[i] + normals[i] * 0.0026)
	if not front.is_empty():
		var facing := arrays.duplicate()
		facing[Mesh.ARRAY_INDEX] = front
		shell.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, facing)
		shell.surface_set_material(shell.get_surface_count()-1, source)
	back.index()
	back.generate_tangents()
	var optical_mesh := back.commit()
	optical_mesh.surface_set_material(0, optical_material(name, tiles))
	var node := MeshInstance3D.new()
	node.name = name
	node.mesh = optical_mesh
	chassis.add_child(node)

	var glass := chassis.get_node_or_null("RearLensCovers") as MeshInstance3D
	if glass == null:
		glass = MeshInstance3D.new()
		glass.name = "RearLensCovers"
		glass.mesh = ArrayMesh.new()
		chassis.add_child(glass)
	var plastic := StandardMaterial3D.new()
	plastic.resource_name = name + " outer moulding"
	var tint := Color("cb9d59") if name == "RearIndicators" else (Color("d1d9d7") if name == "ReverseLamps" else Color("a72620"))
	tint.a = 0.06
	plastic.albedo_color = tint
	plastic.roughness = 0.15
	plastic.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cover.index()
	var glazing := cover.commit(glass.mesh as ArrayMesh)
	glazing.surface_set_material(glazing.get_surface_count()-1, plastic)
	return true
