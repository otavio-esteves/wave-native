extends RefCounted
## Pressed tail panel, rear corner radii and molded bumper in chassis metres.

# Broad recess between the two lamps. The plate remains on stand-offs at its
# surveyed location. The rounded shoulder of the pressing runs behind it.
static func tail_sheet(x: float, y: float) -> Vector3:
	var outer := absf(x)
	var recess_x := 1.0 - smoothstep(.272, .307, outer)
	var bottom := smoothstep(.071, .096, y)
	var top := 1.0 - smoothstep(.269, .291, y)
	var corner := smoothstep(.61, .80, outer)
	var depth := lerpf(1.832,1.796,corner) - .030 * recess_x * bottom * top
	var width := .746 - .009 * smoothstep(.12,.26,y) + .005 * smoothstep(.26,.294,y)
	var edge_x := lerpf(x, x*width/.80, smoothstep(.40,.80,outer))
	return Vector3(edge_x, y, depth)

static func hatch_skin(x: float, y: float) -> Vector3:
	var t := clampf((y-.306)/.164,0,1)
	var u := absf(x)/.745
	var z := lerpf(1.832,1.772,t) - .013*pow(u,4)*(1-t)
	# The outer surface is drawn over the upper shoulder and tucked underneath
	# at the hem. These real radii carry a transverse moving highlight.
	z += (1.0 - pow(u, 2.3)) * (.009*sin(PI*t) - .002*exp(-pow((t-.045)/.05,2)))
	return Vector3(x,y,z)

static func sheet_vertex(st: SurfaceTool, p: Vector3, normal: Vector3, color: Color) -> void:
	st.set_color(color)
	st.set_normal(normal)
	st.add_vertex(p)

static func loft(st: SurfaceTool, columns: PackedFloat32Array, rows: PackedFloat32Array, hatch: bool, color: Color) -> void:
	for i in columns.size()-1:
		for k in rows.size()-1:
			for corner: Vector2i in [Vector2i(0,0),Vector2i(1,1),Vector2i(1,0),Vector2i(0,0),Vector2i(0,1),Vector2i(1,1)]:
				var x := columns[i+corner.x]
				var y := rows[k+corner.y]
				var p: Vector3
				var across: Vector3
				var up: Vector3
				if hatch:
					p = hatch_skin(x,y)
					across = hatch_skin(x+.0002,y)-hatch_skin(x-.0002,y)
					up = hatch_skin(x,y+.0002)-hatch_skin(x,y-.0002)
				else:
					p = tail_sheet(x,y)
					across = tail_sheet(x+.0002,y)-tail_sheet(x-.0002,y)
					up = tail_sheet(x,y+.0002)-tail_sheet(x,y-.0002)
				sheet_vertex(st,p,across.cross(up).normalized(),color)

static func roof_return(u: float, v: float) -> Vector3:
	var start_z := .7536
	var end_z := .852
	var side := lerpf(.5973,.597,v)*u
	var roll := maxf(0.0,(absf(u)-.955)/.045)
	var crown := (1-u*u)*(.024+.016*sin(PI*.9))+.012*(1-roll*roll)
	var start_y := .9059+crown
	var end_y := .907
	var tang_a := .0011 - .0047*(1-u*u)
	var tang_b := -.043*(1-smoothstep(.82,1.0,absf(u)))
	var y := (2*v*v*v-3*v*v+1)*start_y + (v*v*v-2*v*v+v)*tang_a
	y += (-2*v*v*v+3*v*v)*end_y + (v*v*v-v*v)*tang_b
	return Vector3(side,y,lerpf(start_z,end_z,v))

# The last roof bay turns onto the liftgate in a pressed radius. The old flat
# closure left a vertical 36 mm ledge above the glass at the centre of the car.
static func roll_roof(st: SurfaceTool, color: Color) -> void:
	var profile := [-1.0,-.995,-.983,-.955,-.90,-.75,-.50,-.25,0,.25,.50,.75,.90,.955,.983,.995,1.0]
	for col in profile.size()-1:
		for row in 12:
			for corner: Vector2i in [Vector2i(0,0),Vector2i(1,0),Vector2i(1,1),Vector2i(0,0),Vector2i(1,1),Vector2i(0,1)]:
				var u: float = profile[col+corner.x]
				var v := (row+corner.y)/12.0
				var dx := roof_return(minf(1,u+.0001),v)-roof_return(maxf(-1,u-.0001),v)
				var dz := roof_return(u,v+.0001)-roof_return(u,v-.0001)
				sheet_vertex(st,roof_return(u,v),dz.cross(dx).normalized(),color)

static func press_tail(arrays: Array) -> Array:
	var p: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var enamel := Color.WHITE
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(0,idx.size(),3):
		var j := idx[k]
		var center := (p[j]+p[idx[k+1]]+p[idx[k+2]])/3.0
		if center.z > .75361 and center.z < .8521 and absf(center.x) < .5975 and center.y > .905 and n[j].y > .17:
			continue
		if absf(center.z-.852) < .0001 and center.y >= .9069 and absf(center.x)<.598:
			continue
		if center.z > 1.779 and center.y > .0004 and center.y < .294 and n[j].z > .15:
			enamel = colors[j]
			continue
		if center.z > 1.747 and center.y > .306 and center.y < .470 and n[j].z > .40 and absf(center.x) < .744:
			enamel = colors[j]
			continue
		for l in 3:
			j = idx[k+l]
			sheet_vertex(st,p[j],n[j],colors[j])
	var cols := PackedFloat32Array()
	for i in 81:
		cols.append((i-40)*.020)
	for edge: float in [-.305,-.299,-.292,-.285,-.278,.278,.285,.292,.299,.305]:
		cols.append(edge)
	cols.sort()
	loft(st,cols,PackedFloat32Array([.001,.062,.070,.074,.079,.085,.091,.096,.104,.180,.250,.267,.272,.277,.282,.287,.291,.294]),false,enamel)
	var hatch_columns := PackedFloat32Array()
	for i in 69:
		hatch_columns.append(lerpf(-.744, .744, i/68.0))
	loft(st,hatch_columns,PackedFloat32Array([.306,.308,.311,.314,.319,.329,.345,.368,.394,.419,.437,.449,.460,.466,.470]),true,enamel)
	roll_roof(st,enamel)
	st.index()
	return st.commit_to_arrays()

static func remove_accessory(p: Vector3) -> bool:
	if absf(absf(p.x)-.241) < .008 and absf(p.y-.198) < .008 and p.z > 1.78:
		return true
	# The molded wiper replaces the flat strips on the inclined rear window.
	var outward := Vector3(0,.903,.429)
	var height := (p-Vector3(0,.470,1.772)).dot(Vector3(0,.429,-.903))
	var lift := (p-Vector3(0,.470,1.772)).dot(outward)
	return p.x > -.064 and p.x < .428 and height > .084 and height < .293 and lift > .010 and lift < .062

static func shell_point(p: Vector3) -> Vector3:
	var q := p
	if absf(p.x) > .61 and p.y < .285 and p.y > -.24:
		var d := Vector2((absf(p.z)-1.179)/.331,maxf(p.y+.126,0.0)/.335).length()
		var lip := smoothstep(.924,.987,d)*(1.0-smoothstep(1.022,1.235,d))
		q.x += signf(p.x) * .020 * lip * smoothstep(.61,.745,absf(p.x))
	if p.z < .04: return q
	if p.y > .420:
		var fraction := clampf((p.y-.466)/.441,0,1)
		var rear := smoothstep(.04,.83,p.z)
		# Longer roof aft of the B post, with an inclined and radiused hinge.
		q.z += .170 * fraction * rear
		q.y += .015 * sin(PI*clampf((p.z+.13)/1.03,0,1)) * smoothstep(.84,.93,p.y)
		var trailing_edge := 1.405-1.55*(p.y-.515)
		var fixed_glass := smoothstep(.20,.02,absf(p.z-trailing_edge)) * smoothstep(.49,.62,absf(p.x))
		q.z += fixed_glass * .091*sin(PI*clampf((p.y-.49)/.37,0,1))
		# Blend the side and hatch pressings at the C-pillar ridge.
		var rail_x := lerpf(.742,.597,fraction)
		var rail_z := lerpf(1.772,.852,fraction)
		var dist := Vector2(absf(p.x)-rail_x,(p.z-rail_z)*.61).length()
		var press := exp(-pow(dist/.047,2)) * smoothstep(.425,.485,p.y)
		q.x -= signf(p.x)*.006*press
		q.z -= .006*press
		# The lower hatch rail rolls into the upper face above the badges.
		var belt := exp(-pow((p.y-.470)/.034,2))*smoothstep(1.63,1.74,p.z)
		q.y -= .004*belt
		q.z += .016*belt
	if p.z > 1.61 and p.y > -.02 and p.y < .415:
		var row := smoothstep(.030,.082,p.y)*(1.0-smoothstep(.282,.308,p.y))
		var x := absf(p.x)
		# Compress the lamps towards each outer corner and open the recess
		# around the plate. Keep the plate and the outside width stationary.
		var offset := .116 * smoothstep(.198,.309,x) * (1.0-smoothstep(.309,.779,x))
		q.x += signf(p.x) * row * smoothstep(1.65,1.775,p.z)*offset
	if p.z > .50 and p.y > .286 and p.y < .50:
		var outer := smoothstep(.52,.75,absf(p.x)) * smoothstep(.286,.32,p.y) * (1-smoothstep(.455,.50,p.y))
		q.z -= .025 * outer * smoothstep(1.62,1.79,p.z)
		q.x -= signf(p.x)*.011*outer*smoothstep(1.58,1.80,p.z)
	return q

static func bumper_point(p: Vector3) -> Vector3:
	if p.z < -1.42:
		var wrap := smoothstep(-1.88,-1.61,p.z)*smoothstep(.55,.74,absf(p.x))
		return p + Vector3(signf(p.x)*.010, .015, .064)*wrap
	if p.z < 1.37: return p
	var around := smoothstep(1.38,1.84,p.z)
	var height := smoothstep(-.19,.037,p.y)
	var q := p
	q.z += around * (.034 + .019*height + .014*exp(-pow((p.y+.038)/.055,2)))
	q.y += .028 * smoothstep(1.38,1.67,p.z)
	q.x += signf(p.x) * .014 * smoothstep(.60,.76,absf(p.x))*smoothstep(1.40,1.62,p.z)
	return q

static func normal_at(p: Vector3, n: Vector3, bumper: bool) -> Vector3:
	var h := .0003
	var a := p + Vector3(h,0,0)
	var b := p + Vector3(0,h,0)
	var c := p + Vector3(0,0,h)
	var q := bumper_point(p) if bumper else shell_point(p)
	var frame := Basis((bumper_point(a) if bumper else shell_point(a))-q,
			(bumper_point(b) if bumper else shell_point(b))-q, (bumper_point(c) if bumper else shell_point(c))-q)
	return (frame.inverse().transposed()*n).normalized()

static func bumper_uvs(arrays: Array) -> Array:
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var uv := PackedVector2Array()
	uv.resize(positions.size())
	for i in positions.size():
		var p := positions[i]
		var wrap := smoothstep(.58,.79,absf(p.x))
		var side := absf(p.x) + wrap*(1.89-absf(p.z))
		var rise := p.y + absf(normals[i].y)*(1.89-absf(p.z))
		uv[i] = Vector2(signf(p.x)*side,rise)*10.5
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TANGENT] = null
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var st := SurfaceTool.new()
	st.create_from(mesh,0)
	st.generate_tangents()
	return st.commit_to_arrays()

static func conform_material(mat: Material) -> bool:
	var label := mat.resource_name.trim_prefix("Hatch1000_")
	return label in ["paint","bumper","steel","plate","lens","optic_cover","dark","chrome","wiper","rub_strip","glass","headlining","turn_lamp","reverse_lamp","tail_lamp","reflex_lens"] or not mat.resource_name.begins_with("Hatch1000_")

# Original frame strips have metre-long edges beside finely sampled glazing.
# Bisect both sides of each shared boundary before rolling the pillar; this
# keeps the rubber channel and its painted surround coincident after pressing.
static func cut_edges(data: Array, relative: Transform3D) -> Array:
	var positions: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
	var tex := PackedVector2Array()
	var tex2 := PackedVector2Array()
	var colors := PackedColorArray()
	var tangents := PackedFloat32Array()
	if data[Mesh.ARRAY_TEX_UV] != null: tex = data[Mesh.ARRAY_TEX_UV]
	if data[Mesh.ARRAY_TEX_UV2] != null: tex2 = data[Mesh.ARRAY_TEX_UV2]
	if data[Mesh.ARRAY_COLOR] != null: colors = data[Mesh.ARRAY_COLOR]
	if data[Mesh.ARRAY_TANGENT] != null: tangents = data[Mesh.ARRAY_TANGENT]
	var todo: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	if todo.is_empty():
		todo.resize(positions.size())
		for k in todo.size(): todo[k] = k
	var output := PackedInt32Array()
	var cache := {}
	while not todo.is_empty():
		var k := todo.size()-3
		var a := todo[k]
		var b := todo[k+1]
		var c := todo[k+2]
		todo.resize(k)
		var p := relative*positions[a]
		var q := relative*positions[b]
		var r := relative*positions[c]
		if maxf(p.z,maxf(q.z,r.z)) < .32 or maxf(p.y,maxf(q.y,r.y)) < .30:
			output.append_array(PackedInt32Array([a,b,c]))
			continue
		var longest := p.distance_squared_to(q)
		var second := q.distance_squared_to(r)
		var third := r.distance_squared_to(p)
		if second > longest and second >= third:
			var old := a
			a = b
			b = c
			c = old
			longest = second
		elif third > longest:
			var old := b
			b = a
			a = c
			c = old
			longest = third
		var middle := (p+q+r)/3.0
		var hinge := absf(middle.z-.85)<.14 and middle.y>.825
		var rear_rail := absf(middle.y-.47)<.08 and middle.z>1.58
		var edge_length := .045 if hinge or rear_rail else .080
		if longest < edge_length * edge_length:
			output.append_array(PackedInt32Array([a,b,c]))
			continue
		var edge := Vector2i(mini(a,b),maxi(a,b))
		var mid: int = cache.get(edge,-1)
		if mid < 0:
			mid = positions.size()
			cache[edge] = mid
			positions.append((positions[a]+positions[b])*.5)
			normals.append((normals[a]+normals[b]).normalized())
			if not colors.is_empty(): colors.append(colors[a].lerp(colors[b],.5))
			if not tex.is_empty(): tex.append((tex[a]+tex[b])*.5)
			if not tex2.is_empty(): tex2.append((tex2[a]+tex2[b])*.5)
			if not tangents.is_empty():
				var av := Vector3(tangents[4*a],tangents[4*a+1],tangents[4*a+2])
				var bv := Vector3(tangents[4*b],tangents[4*b+1],tangents[4*b+2])
				var tangent := (av+bv).normalized()
				tangents.append_array(PackedFloat32Array([tangent.x,tangent.y,tangent.z,tangents[4*a+3]]))
		todo.append_array(PackedInt32Array([a,mid,c,mid,b,c]))
	data[Mesh.ARRAY_VERTEX] = positions
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_INDEX] = output
	if not colors.is_empty(): data[Mesh.ARRAY_COLOR] = colors
	if not tex.is_empty(): data[Mesh.ARRAY_TEX_UV] = tex
	if not tex2.is_empty(): data[Mesh.ARRAY_TEX_UV2] = tex2
	if not tangents.is_empty(): data[Mesh.ARRAY_TANGENT] = tangents
	return data

static func conform(part: MeshInstance3D, relative: Transform3D) -> void:
	var old := part.mesh
	var output := ArrayMesh.new()
	output.resource_name = old.resource_name
	var inverse := relative.affine_inverse()
	for i in old.get_surface_count():
		var data := old.surface_get_arrays(i)
		var mat := old.surface_get_material(i)
		if mat != null and conform_material(mat):
			var label := mat.resource_name
			var bumper := label in ["Hatch1000_bumper","Bumper tread"]
			if label in ["Hatch1000_paint","Hatch1000_dark","Hatch1000_rub_strip","Hatch1000_glass","Glass inside","EPDM rubber","WindowHeater"]:
				data = cut_edges(data,relative)
			var positions: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
			var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
			var colors: PackedColorArray = data[Mesh.ARRAY_COLOR] if data[Mesh.ARRAY_COLOR] != null else PackedColorArray()
			for k in positions.size():
				var p := relative*positions[k]
				if (p.z < -1.65 and not bumper) or (p.y < -.31 and not bumper):
					continue
				var n := (relative.basis*normals[k]).normalized()
				var q := bumper_point(p) if bumper else shell_point(p)
				if label == "Hatch1000_paint" and p.y > .455 and n.y > -.12:
					# The painted reveal shares the cross-section of the rolled
					# window sill across the entire width, including its corners.
					if p.y > .467 and p.y < .523 and p.z > 1.62 and absf(p.x) < .71 and n.y > .48:
						n = Vector3(.022*p.x, .88, .475).normalized()
					var v := clampf((p.y-.470)/.437,0,1)
					var edge := Vector2(absf(p.x)-lerpf(.742,.597,v),(p.z-lerpf(1.772,.852,v))*.60).length()
					var roll := 1.0-smoothstep(.001,.048,edge)
					var bevel := Vector3(signf(p.x)*.72,.59,.37).normalized()
					if n.dot(bevel) > .20:
						n = n.slerp(bevel,roll*.91)
					var centre := 1.0-smoothstep(.012,.055,absf(p.y-.471))
					if p.z > 1.65 and n.z > .18:
						n = n.slerp(Vector3(0,.70,.71),centre*.63)
				if bumper and p.z > 1.48 and not colors.is_empty():
					var tint := colors[k]
					var level := 2.57 + .81*smoothstep(-.073,.04,p.y)
					colors[k] = Color(tint.r*level,tint.g*level,tint.b*level,1)
				positions[k] = inverse*q
				var formed_normal := normal_at(p,n,bumper)
				if label == "Hatch1000_paint" and p.y > .479 and p.y < .904:
					var t := clampf((p.y-.470)/.437,0,1)
					var dx := absf(p.x)-lerpf(.742,.597,t)
					var dz := (p.z-lerpf(1.772,.852,t))*.58
					var near_rail := 1.0-smoothstep(.024,.072,Vector2(dx,dz).length())
					if near_rail > 0 and n.y + n.x*signf(p.x) + n.z > .60:
						var face := Vector3(signf(p.x),.22,.04).normalized()
						var bridge := Vector3(0,.83,.56).normalized().slerp(face,smoothstep(-.045,.047,dx-dz))
						formed_normal = formed_normal.slerp(bridge,near_rail)
				normals[k] = (inverse.basis*formed_normal).normalized()
			data[Mesh.ARRAY_VERTEX] = positions
			data[Mesh.ARRAY_NORMAL] = normals
			if not colors.is_empty():
				data[Mesh.ARRAY_COLOR] = colors
		output.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		output.surface_set_material(i,mat)
	part.mesh = output

static func shape_chassis(body: MeshInstance3D) -> void:
	conform(body, Transform3D.IDENTITY)
	for node in body.get_children():
		if node is MeshInstance3D:
			conform(node,node.transform)
