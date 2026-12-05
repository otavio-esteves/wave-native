extends SceneTree
## Offline conversion of the three Wave meshes listed in assets/gol/README.md.
## Run in a temporary Godot project containing the pinned legacy resources.

const Coachwork = preload("gol_coachwork.gd")
const Paint = preload("gol_paint.gd")
const Trim = preload("gol_trim.gd")
const Handwheel = preload("gol_handwheel.gd")
const Wheel = preload("gol_wheel.gd")
const Lenses = preload("gol_lenses.gd")
const SOURCE := "res://assets/models/hatch_1000/"
const TEXTURES := "res://assets/textures/hatch_1000/"
var texture_cache := {}
var art_dir := ""
var visibility_ramp: Texture2D

func resized_texture(image: Image, limit: int) -> Texture2D:
	if image.is_compressed():
		image.decompress()
	var scale := minf(1.0, float(limit) / maxi(image.get_width(), image.get_height()))
	if scale < 1.0:
		image.resize(maxi(1, roundi(image.get_width() * scale)), maxi(1, roundi(image.get_height() * scale)), Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(image)

func color_texture(path: String, limit: int = 512) -> Texture2D:
	if not texture_cache.has(path):
		var image := Image.load_from_file(ProjectSettings.globalize_path(path))
		if image == null or image.is_empty():
			fail("Imagem ausente: " + path)
			return null
		texture_cache[path] = resized_texture(image, limit)
	return texture_cache[path]

func from_legacy(texture: Texture2D) -> Texture2D:
	var path := texture.resource_path
	if path.begins_with(TEXTURES):
		return color_texture(path, 768)
	if not texture_cache.has(path):
		var image := texture.get_image()
		if image == null or image.is_empty():
			fail("Falha ao extrair a textura embutida " + path)
			return null
		texture_cache[path] = resized_texture(image, 512)
	return texture_cache[path]

func surface_material(original: Material, has_uv: bool, baked_cabin: bool) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.resource_name = original.resource_name
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.7
	if original is StandardMaterial3D:
		mat.albedo_color = original.albedo_color
		mat.metallic = original.metallic
		mat.roughness = original.roughness
		mat.transparency = original.transparency
		mat.alpha_scissor_threshold = original.alpha_scissor_threshold
		mat.cull_mode = original.cull_mode
		if original.albedo_texture and has_uv:
			mat.albedo_texture = from_legacy(original.albedo_texture)
		if original.normal_enabled and original.normal_texture and has_uv:
			mat.normal_texture = from_legacy(original.normal_texture)
			mat.normal_enabled = true
			mat.normal_scale = original.normal_scale
			if original.roughness_texture and original.roughness_texture_channel == BaseMaterial3D.TEXTURE_CHANNEL_ALPHA:
				mat.roughness_texture = mat.normal_texture
				mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_ALPHA
	if baked_cabin:
		mat.ao_enabled = true
		mat.ao_on_uv2 = has_uv
		mat.ao_texture = visibility_ramp
	match mat.resource_name.trim_prefix("Hatch1000_"):
		"paint":
			mat.albedo_color = Color("ad2b25")
			mat.metallic = 0.07
			mat.roughness = 0.30
			mat.clearcoat_enabled = true
			mat.clearcoat = 1.0
			mat.clearcoat_roughness = 0.13
		"headlight_glass":
			mat.albedo_texture = Lenses.reflector(color_texture(TEXTURES + "farol.jpg"))
			mat.albedo_color = Color.WHITE
			mat.roughness = 0.25
			mat.metallic = 0.18
		"optic_cover":
			mat.albedo_color = Color(0.95,0.98,1.0,0.035).linear_to_srgb()
		"turn_lamp":
			mat.albedo_texture = Lenses.colored_lens(color_texture(TEXTURES + "seta.jpg"), true)
		"tail_lamp", "reflex_lens":
			var key := "daylight red lens"
			if not texture_cache.has(key):
				texture_cache[key] = Lenses.colored_lens(color_texture(TEXTURES + "lanterna.jpg"), false)
			mat.albedo_texture = texture_cache[key]
		"reverse_lamp":
			mat.albedo_color = Color(0.91,0.93,0.91).linear_to_srgb()
		"wiper":
			mat.albedo_color = Color(0.70, 0.70, 0.70).linear_to_srgb()
			mat.roughness = 0.78
			mat.metallic = 0.06
		"glass":
			mat.albedo_color = Color(0.61, 0.64, 0.62, 0.34)
			mat.metallic = 0.75
			mat.roughness = 0.075
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.cull_mode = BaseMaterial3D.CULL_BACK
	return mat

func convert_mesh(filename: String) -> ArrayMesh:
	var source_path := art_dir.path_join("handwheel.tres") if filename == "steering.tres" else SOURCE + filename
	var source := load(source_path) as ArrayMesh
	if source == null:
		fail("Falha ao abrir " + filename)
		return null
	var result := ArrayMesh.new()
	result.resource_name = filename.get_basename()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var material := source.surface_get_material(i)
		var label := material.resource_name.trim_prefix("Hatch1000_")
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		var primary_uv: bool = arrays[Mesh.ARRAY_TEX_UV] != null
		var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var uv2 := PackedVector2Array()
		# Legacy alpha stores local sky visibility, not transparency. A glTF
		# occlusion map indexed by that value attenuates indirect light only.
		var baked_cabin: bool = arrays[Mesh.ARRAY_CUSTOM0] != null and arrays[Mesh.ARRAY_TEX_UV2] != null
		if baked_cabin:
			uv2.resize(colors.size())
		for j in colors.size():
			var linear := colors[j]
			if baked_cabin:
				uv2[j] = Vector2(0.30 + 0.70 * sqrt(linear.a), 0.5)
			if label == "wiper" or (material is StandardMaterial3D and material.vertex_color_is_srgb):
				linear = linear.srgb_to_linear()
			linear.a = 1.0
			if filename == "body_street.res" and label in ["bumper", "dark"]:
				var p := positions[j]
				if p.z < -1.82 and absf(p.x) < 0.416 and p.y < 0.307:
					linear *= 0.28
					linear.a = 1.0
			if label == "glass" and normals[j].z < -0.35:
				linear.a = 0.66
			if filename == "body_street.res" and label in ["dark", "chrome"]:
				# Center the molded rear VW medallion on the hatch pressing.
				var p := positions[j]
				if p.distance_to(Vector3(-0.605, 0.402, 1.81)) < 0.049:
					positions[j] += Vector3(0.605, 0, 0.016)
			colors[j] = linear
		if filename == "body_street.res" and label in ["lens","dark"]:
			var keep := PackedInt32Array()
			var original_indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			for k in range(0, original_indices.size(), 3):
				var p := positions[original_indices[k]]
				if label == "dark" and Coachwork.remove_accessory(p):
					continue
				if label == "lens" and p.x > 0.50 and p.x < 0.67 and p.y > 0.35 and p.y < 0.45 and p.z > 1.76:
					continue
				keep.append_array(original_indices.slice(k,k+3))
			arrays[Mesh.ARRAY_INDEX] = keep
		arrays[Mesh.ARRAY_VERTEX] = positions
		arrays[Mesh.ARRAY_COLOR] = colors
		arrays[Mesh.ARRAY_TEX_UV2] = uv2 if baked_cabin and primary_uv else null
		if baked_cabin and not primary_uv:
			arrays[Mesh.ARRAY_TEX_UV] = uv2
		for attribute in range(Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM3 + 1):
			arrays[attribute] = null
		if filename == "wheel_street.res" and label == "steel":
			arrays = Wheel.stamped_disc(arrays)
		if filename == "body_street.res" and label == "bumper":
			arrays = Coachwork.bumper_uvs(arrays)
			primary_uv = true
		var finished := surface_material(material, primary_uv, baked_cabin)
		if label == "bumper":
			finished.normal_scale = .22
		if label == "paint":
			arrays = Coachwork.press_tail(arrays)
			Paint.bake(arrays, finished)
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		result.surface_set_material(i, finished)
	return result

func add_part(parent: Node3D, label: String, mesh: Mesh, offset: Vector3) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = mesh
	part.position = offset
	parent.add_child(part)
	return part

class FinishExtension extends GLTFDocumentExtension:
	func _export_post(state: GLTFState) -> Error:
		var document := state.json
		var used: Array = document.get("extensionsUsed", [])
		for material: Dictionary in document["materials"]:
			var label: String = material.get("name", "")
			if label == "Hatch1000_paint":
				material["extensions"] = Paint.clearcoat(material)
			elif label == "Hatch rear glass":
				material["extensions"] = {"KHR_materials_specular": {"specularFactor": 0.78}}
			elif label in ["Hatch1000_bumper","Hatch1000_dark","Hatch1000_rub_strip","EPDM rubber"]:
				material["extensions"] = {"KHR_materials_specular": {"specularFactor": 0.32}}
			for name: String in material.get("extensions", {}):
				if not used.has(name):
					used.append(name)
		document["extensionsUsed"] = used
		state.json = document
		return OK

# Keep glazing separate so it can receive reflections without projecting an
# opaque shadow through the cabin. The inner face carries a low transmission
# tint; the outer face reflects the yard's light probe at viewing angle.
func mount_body(car: Node3D, model: ArrayMesh) -> MeshInstance3D:
	var shell := ArrayMesh.new()
	shell.resource_name = "Bodywork"
	var chassis := add_part(car, "Body", shell, Vector3(0, 0.41, 0))
	for i in model.get_surface_count():
		var mat := model.surface_get_material(i)
		var data := model.surface_get_arrays(i)
		if Lenses.mount_rear(chassis, shell, mat, data):
			continue
		if mat.resource_name != "Hatch1000_glass":
			shell.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
			shell.surface_set_material(shell.get_surface_count()-1, mat)
			continue
		var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		var exterior: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
		var positions: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var rear_indices := PackedInt32Array()
		var remaining := PackedInt32Array()
		for k in range(0,indices.size(),3):
			var corner := indices[k]
			if positions[corner].z > 0.82 and exterior[corner].z > 0.3:
				rear_indices.append_array(indices.slice(k,k+3))
			else:
				remaining.append_array(indices.slice(k,k+3))
		var rear := mat.duplicate() as StandardMaterial3D
		rear.resource_name = "Hatch rear glass"
		rear.albedo_color = Color(0.381,0.381,0.381,0.25)
		rear.metallic = 0.22
		rear.roughness = 0.12
		var outer := ArrayMesh.new()
		data[Mesh.ARRAY_INDEX] = remaining
		outer.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
		outer.surface_set_material(0,mat)
		data[Mesh.ARRAY_INDEX] = rear_indices
		outer.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
		outer.surface_set_material(1,rear)
		add_part(chassis,"GlassOuter",outer,Vector3.ZERO)
		indices.reverse()
		data[Mesh.ARRAY_INDEX] = indices
		var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
		for k in normals.size():
			normals[k] = -normals[k]
		data[Mesh.ARRAY_NORMAL] = normals
		data[Mesh.ARRAY_TANGENT] = null
		var inside := ArrayMesh.new()
		inside.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		var clear := Trim.finish("Glass inside",Color(0.44,0.46,0.44,0.026),.13,.12)
		clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		inside.surface_set_material(0,clear)
		add_part(chassis,"GlassInner",inside,Vector3.ZERO)
	return chassis

func add_mirror_anchor(car: Node3D) -> void:
	var eye := Vector3(-0.334, 1.152, 0.399)
	var driver := Node3D.new()
	driver.name = "DriverEye"
	driver.position = eye
	car.add_child(driver)
	var base := Vector3(0, 1.229, -0.150)
	var normal := ((eye - base).normalized() + Vector3(0, -0.080, 1).normalized()).normalized()
	var anchor := Node3D.new()
	anchor.name = "MirrorCenter"
	anchor.basis = Basis.looking_at(-normal, Vector3.UP)
	anchor.position = base + normal * 0.0155
	car.add_child(anchor)

# Geometry sits on the original instrument binnacle and follows the tilt of
# its printed face. SpeedNeedle rotates around its local +Z spindle at runtime.
func add_cluster(car: Node3D) -> void:
	var panel := Node3D.new()
	panel.name = "InstrumentCluster"
	panel.position = Vector3(-0.340, 0.956, -0.350)
	panel.rotation.x = -0.07
	car.add_child(panel)
	var face := QuadMesh.new()
	face.size = Vector2(0.312, 0.12168)
	var print_mat := StandardMaterial3D.new()
	print_mat.resource_name = "InstrumentSilkScreen"
	print_mat.roughness = 0.91
	print_mat.albedo_texture = color_texture(art_dir.path_join("cluster.png"), 1200)
	face.material = print_mat
	add_part(panel, "DialFace", face, Vector3(0, 0, 0.005))
	var needle := SurfaceTool.new()
	needle.begin(Mesh.PRIMITIVE_TRIANGLES)
	var heel := Vector3(-0.005, 0, 0)
	var upper := Vector3(0.005, 0.002, 0)
	var point := Vector3(0.049, 0, 0)
	var lower := Vector3(0.005, -0.002, 0)
	for p: Vector3 in [heel, upper, point, heel, point, lower]:
		needle.set_normal(Vector3.BACK)
		needle.add_vertex(p)
	var lacquer := StandardMaterial3D.new()
	lacquer.resource_name = "PointerOrange"
	lacquer.albedo_color = Color("f57624")
	lacquer.roughness = 0.55
	needle.set_material(lacquer)
	var pivot := add_part(panel, "SpeedNeedle", needle.commit(),
		Vector3(0, (234.0 - 240.0) * 0.312 / 1200.0, 0.0065))
	pivot.rotation.z = deg_to_rad(-135)
	var hub := CylinderMesh.new()
	hub.top_radius = 0.0045
	hub.bottom_radius = 0.0058
	hub.height = 0.0028
	hub.radial_segments = 24
	var graphite := StandardMaterial3D.new()
	graphite.albedo_color = Color("262624")
	graphite.roughness = 0.62
	hub.material = graphite
	add_part(panel, "Spindle", hub, pivot.position + Vector3.BACK * 0.0015).rotation.x = PI / 2

func hatch_badge(body: Node3D, name: String, texture: String, size: Vector2, position: Vector3) -> void:
	var carrier := SurfaceTool.new()
	carrier.begin(Mesh.PRIMITIVE_TRIANGLES)
	var silver := StandardMaterial3D.new()
	silver.resource_name = name + " metal"
	silver.albedo_texture = color_texture(art_dir.path_join(texture), 600)
	if name == "RearScript":
		var imprint := silver.albedo_texture.get_image()
		for y in imprint.get_height():
			for x in imprint.get_width():
				var c := imprint.get_pixel(x,y)
				c.a *= smoothstep(.14,.34,c.r)
				imprint.set_pixel(x,y,c)
		silver.albedo_texture = ImageTexture.create_from_image(imprint)

	silver.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	silver.roughness = 0.40
	silver.metallic = 0.30
	for col in 18:
		for corner: Vector2 in [Vector2(0,0),Vector2(1,1),Vector2(1,0),Vector2(0,0),Vector2(0,1),Vector2(1,1)]:
			var u := (col+corner.x)/18.0
			var v := corner.y
			var x := position.x+(u-.5)*size.x
			var y := position.y+(v-.5)*size.y
			var point := Coachwork.hatch_skin(x,y)
			var across := Coachwork.hatch_skin(x+.001,y)-Coachwork.hatch_skin(x-.001,y)
			var up := Coachwork.hatch_skin(x,y+.001)-Coachwork.hatch_skin(x,y-.001)
			var normal := across.cross(up).normalized()
			carrier.set_uv(Vector2(u,1.0-v))
			carrier.set_normal(normal)
			carrier.add_vertex(point+normal*.0023)
	carrier.set_material(silver)
	carrier.index()
	add_part(body,name,carrier.commit(),Vector3.ZERO)

func heater_depth(glass: PackedVector3Array, x: float, y: float) -> float:
	for i in range(0, glass.size(), 3):
		var hit = Geometry3D.ray_intersects_triangle(Vector3(x, y, 3), Vector3.FORWARD, glass[i], glass[i+1], glass[i+2])
		if hit != null:
			return hit.z + 0.001
	fail("Grade térmica fora do vidro traseiro")
	return 0.0

func add_heater(node: Node3D, mesh: ArrayMesh) -> void:
	var glass := PackedVector3Array()
	for i in mesh.get_surface_count():
		if mesh.surface_get_material(i).resource_name == "Hatch1000_glass":
			var data := mesh.surface_get_arrays(i)
			for index: int in data[Mesh.ARRAY_INDEX]:
				var p: Vector3 = data[Mesh.ARRAY_VERTEX][index]
				if p.z > 0.82 and data[Mesh.ARRAY_NORMAL][index].z > 0.3:
					glass.append(p)
	var strips := SurfaceTool.new()
	strips.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in 8:
		var width := lerpf(0.578, 0.491, row/7.0)
		for col in 16:
			for corner: Vector2 in [Vector2(0,0),Vector2(0,1),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(1,0)]:
				var x := width * (2.0*(col + corner.x)/16.0 - 1.0)
				var y := 0.550 + row * 0.041 + (corner.y - 0.5)*0.0013
				strips.set_normal(Vector3(0, 0.90, 0.43).normalized())
				strips.add_vertex(Vector3(x,y,heater_depth(glass,x,y)))
	var copper := StandardMaterial3D.new()
	copper.resource_name = "WindowHeater"
	copper.albedo_color = Color("49352f")
	copper.roughness = 0.7
	copper.cull_mode = BaseMaterial3D.CULL_DISABLED
	strips.set_material(copper)
	strips.index()
	add_part(node, "RearDemister", strips.commit(), Vector3.ZERO)

var failed := false

func fail(message: String) -> void:
	printerr(message)
	failed = true

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		printerr("Uso: --script export_gol.gd -- /caminho/gol.glb /caminho/art")
		quit(2)
		return
	art_dir = args[1]
	var ramp := Image.create_empty(256, 1, false, Image.FORMAT_RGB8)
	for i in 256:
		ramp.set_pixel(i, 0, Color(i/255.0, i/255.0, i/255.0))
	visibility_ramp = ImageTexture.create_from_image(ramp)
	var car := Node3D.new()
	car.name = "Gol1000"
	var body := convert_mesh("body_street.res")
	var wheel := convert_mesh("wheel_street.res")
	var steering := convert_mesh("steering.tres")
	if failed:
		car.free()
		quit(1)
		return
	Handwheel.apply_finish(steering)
	var chassis := mount_body(car, body)
	add_cluster(car)
	add_mirror_anchor(car)
	hatch_badge(chassis, "RearScript", "hatch_script.png", Vector2(.260,.034), Vector3(-.52,.399,1.808))
	hatch_badge(chassis, "RearGol1000", "model_1000.png", Vector2(.157,.061), Vector3(.566,.398,1.808))
	Trim.add_window_beads(chassis,body)
	Trim.add_side_mirrors(chassis)
	Trim.add_bumper_tread(chassis)
	Trim.add_back_wiper(chassis)
	add_heater(chassis, body)
	Coachwork.shape_chassis(chassis)
	if failed:
		car.free()
		quit(1)
		return
	add_part(car, "SteeringWheel", steering, Vector3(-0.34, 0.912, -0.196))
	for front: bool in [true, false]:
		for left: bool in [true, false]:
			var label := ("Front" if front else "Rear") + ("Left" if left else "Right")
			var wheel_x := (0.675 if front else 0.685) * (-1 if left else 1)
			var pivot := Node3D.new()
			pivot.name = label
			pivot.position = Vector3(wheel_x, 0.284, -1.179 if front else 1.179)
			car.add_child(pivot)
			var part := add_part(pivot, "Wheel", wheel, Vector3.ZERO)
			part.rotation.z = PI / 2

	var doc := GLTFDocument.new()
	doc.root_node_mode = GLTFDocument.ROOT_NODE_MODE_KEEP_ROOT
	var enamel := FinishExtension.new()
	GLTFDocument.register_gltf_document_extension(enamel)
	var state := GLTFState.new()
	var error := doc.append_from_scene(car, state)
	if error == OK:
		error = doc.write_to_filesystem(state, args[0])
	car.free()
	if error != OK:
		printerr("Falha ao exportar GLB: " + error_string(error))
	quit(0 if error == OK else 1)
