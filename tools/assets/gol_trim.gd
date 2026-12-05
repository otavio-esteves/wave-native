extends RefCounted
## Exterior finish fitted to the measured hatch panels and mirror housings.

static func finish(label: String, tint: Color, roughness: float, metal := 0.0) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.resource_name = label
	mat.albedo_color = tint
	mat.roughness = roughness
	mat.metallic = metal
	return mat

static func attach(body: Node3D, label: String, surface: SurfaceTool, mat: StandardMaterial3D) -> void:
	surface.set_material(mat)
	surface.index()
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = surface.commit()
	body.add_child(part)

static func quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, outward: Vector3) -> void:
	var normal := (b-a).cross(c-a).normalized()
	var corners := [a,b,c,a,c,d]
	if normal.dot(outward) > 0:
		corners = [a,c,b,a,d,c]
	else:
		normal = -normal
	for p: Vector3 in corners:
		st.set_normal(normal)
		st.add_vertex(p)

# Sweep a molded oval section along a continuous tangent. The eight radial
# normals round the silhouette and preserve a narrow specular highlight.
static func edge_bead(st: SurfaceTool, path: PackedVector3Array, normal: Vector3, width: float, height: float) -> void:
	var directions := PackedVector3Array()
	for i in path.size():
		var tangent := (path[mini(path.size()-1,i+1)] - path[maxi(i-1,0)]).normalized()
		directions.append(normal.cross(tangent).normalized())
	for i in path.size()-1:
		for r in 8:
			var a := r*TAU/8.0
			var b := (r+1)*TAU/8.0
			var u := path[i]+normal*height*cos(a)+directions[i]*width*sin(a)
			var v := path[i+1]+normal*height*cos(a)+directions[i+1]*width*sin(a)
			var w := path[i+1]+normal*height*cos(b)+directions[i+1]*width*sin(b)
			var t := path[i]+normal*height*cos(b)+directions[i]*width*sin(b)
			quad(st,u,v,w,t,normal*cos((a+b)/2)+directions[i]*sin((a+b)/2))

# A continuous locking bead seats inside the existing rubber glazing channel.
# Opposite directed edges cancel, leaving the six boundaries of the glass.
static func add_window_beads(body: Node3D, model: ArrayMesh) -> void:
	var glass_index := -1
	for i in model.get_surface_count():
		if model.surface_get_material(i).resource_name == "Hatch1000_glass":
			glass_index = i
	var data := model.surface_get_arrays(glass_index)
	var positions: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var points := {}
	var reverse_edges := {}
	for k in range(0,indices.size(),3):
		for j in 3:
			var p := positions[indices[k+j]]
			var q := positions[indices[k+(j+1)%3]]
			var a := Vector3i((p*100000).round())
			var b := Vector3i((q*100000).round())
			if a == b:
				continue
			points[a] = p
			if reverse_edges.has([b,a]):
				reverse_edges.erase([b,a])
			else:
				reverse_edges[[a,b]] = true
	var next := {}
	for edge: Array in reverse_edges:
		next[edge[0]] = edge[1]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	while not next.is_empty():
		var key: Vector3i = next.keys()[0]
		var path := PackedVector3Array()
		var center := Vector3.ZERO
		while next.has(key):
			var p: Vector3 = points[key]
			center += p
			path.append(p)
			var following: Vector3i = next[key]
			next.erase(key)
			key = following
		if path.size() < 3:
			continue
		center /= path.size()
		var normal := Vector3.ZERO
		for i in path.size():
			normal += (path[i]-center).cross(path[(i+1)%path.size()]-center)
		normal = normal.normalized()
		if normal.dot(center-Vector3(0,.35,.25)) < 0:
			normal = -normal
		for i in path.size():
			path[i] += normal * .006
		path.append(path[0])
		edge_bead(st,path,normal,.011,.0055)
	attach(body,"WindowLockStrips",st,finish("EPDM rubber",Color("242320"),.64))

static func add_pressings(body: Node3D) -> void:
	var folds := SurfaceTool.new()
	var brightwork := SurfaceTool.new()
	folds.begin(Mesh.PRIMITIVE_TRIANGLES)
	brightwork.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side: float in [-1.0,1.0]:
		var edge := PackedVector3Array()
		for p: Vector3 in [Vector3(.577,.911,.850),Vector3(.587,.905,.865),Vector3(.605,.849,.987),Vector3(.710,.516,1.685),Vector3(.718,.476,1.764),Vector3(.721,.462,1.779),Vector3(.731,.409,1.798),Vector3(.734,.356,1.813),Vector3(.727,.318,1.824),Vector3(.710,.308,1.830)]:
			edge.append(p*Vector3(side,1,1))
		edge_bead(folds,edge,Vector3(0,.42,.91),.005,.003)
		# Folded paint on the liftgate creates a roll of light beside the gap.
		for k in edge.size():
			edge[k] += Vector3(-side*.007,.001,0)
		edge_bead(brightwork,edge,Vector3(0,.44,.90),.0055,.0038)
	attach(body,"GuttersAndHatchSeams",folds,finish("Pressed seam",Color("332423"),.57))
	attach(body,"LiftgateReturns",brightwork,finish("Painted hatch lip",Color("9b2923"),.32,.05))

static func add_side_mirrors(body: Node3D) -> void:
	var silver := finish("Mirror silver",Color("e8ebe8"),.055,.99)
	for side: float in [-1.0,1.0]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var half_size := Vector2(.066,.0325)
		var center := Vector3(side*.847,.490,-.47535)
		var view_dir := (Vector3(-.334,.742,.399) - center).normalized()
		var sight := Vector3(side*.27,-.085,1).normalized()
		var axis := (view_dir+sight).normalized()
		var ring := PackedVector3Array()
		for corner in 4:
			for arc in 6:
				var angle := (corner+arc/5.0) * PI/2
				var outer := Vector2(1.0 if corner == 0 or corner == 3 else -1.0,1.0 if corner < 2 else -1.0)
				var p := outer*(half_size-Vector2.ONE*.005) + Vector2(cos(angle),sin(angle))*.005
				ring.append(center + Vector3(p.x,p.y,0))
		for i in ring.size():
			for p: Vector3 in [center,ring[(i+1)%ring.size()],ring[i]]:
				var local := p - center
				st.set_normal((axis+Vector3(local.x*1.5,local.y*1.6,0)).normalized())
				st.add_vertex(p)
		attach(body,"LeftMirror" if side < 0 else "RightMirror",st,silver)
