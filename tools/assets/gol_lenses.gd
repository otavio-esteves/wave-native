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
