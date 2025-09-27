import os
from PIL import Image

# supported image formats
EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif')
# supported text formats for reference replacement
TEXT_EXTENSIONS = ('.html', '.htm', '.php', '.js', '.css', '.txt')

def optimize_images(root_dir, log_file="log.md"):
	log_lines = ["# Image Optimization Log\n"]
	total_original = 0
	total_final = 0
	changed_files = {}

	for subdir, _, files in os.walk(root_dir):
		for file in files:
			if file.lower().endswith(EXTENSIONS):
				file_path = os.path.join(subdir, file)
				try:
					# get initial size
					initial_size = os.path.getsize(file_path)
					total_original += initial_size

					# open image
					img = Image.open(file_path).convert("RGB")

					# new path with webp extension
					new_filename = os.path.splitext(file)[0] + ".webp"
					new_path = os.path.join(subdir, new_filename)

					# save as webp with quality 85
					img.save(new_path, "WEBP", quality=85)
					after_webp_size = os.path.getsize(new_path)

					# resize keeping ratio, min axis = 500px
					width, height = img.size
					min_axis = min(width, height)

					if min_axis > 500:
						ratio = 500 / min_axis
						new_size = (int(width * ratio), int(height * ratio))
						img_resized = img.resize(new_size, Image.LANCZOS)
						img_resized.save(new_path, "WEBP", quality=85)

					after_resize_size = os.path.getsize(new_path)
					total_final += after_resize_size

					# delete old file
					os.remove(file_path)

					# log entry with percents
					p_webp = 100 * (initial_size - after_webp_size) / initial_size
					p_resize = 100 * (initial_size - after_resize_size) / initial_size
					log_lines.append(
						f"**{file} → {new_filename}**\n"
						f"- Original size: {initial_size/1024:.1f} KB\n"
						f"- After WebP: {after_webp_size/1024:.1f} KB ({p_webp:.1f}%)\n"
						f"- After Resize: {after_resize_size/1024:.1f} KB ({p_resize:.1f}%)\n"
					)

					changed_files[file] = new_filename

				except Exception as e:
					log_lines.append(f"**{file}** - ERROR: {e}\n")

	# summary
	if total_original > 0:
		total_saved = total_original - total_final
		total_percent = 100 * total_saved / total_original
		summary = (
			"\n# Summary\n"
			f"- Total original size: {total_original/1024:.1f} KB\n"
			f"- Total optimized size: {total_final/1024:.1f} KB\n"
			f"- Total saved: {total_saved/1024:.1f} KB ({total_percent:.1f}%)\n"
		)
		log_lines.append(summary)

	# write log
	with open(log_file, "w", encoding="utf-8") as f:
		f.write("\n".join(log_lines))

	print("Optimization complete. See log.md for details.")
	return changed_files


def update_references(search_dir, changed_files):
	for subdir, _, files in os.walk(search_dir):
		for file in files:
			if file.lower().endswith(TEXT_EXTENSIONS):
				file_path = os.path.join(subdir, file)
				try:
					with open(file_path, "r", encoding="utf-8") as f:
						content = f.read()
					original_content = content
					for old, new in changed_files.items():
						content = content.replace(old, new)
					if content != original_content:
						with open(file_path, "w", encoding="utf-8") as f:
							f.write(content)
						print(f"Updated references in {file_path}")
				except Exception as e:
					print(f"Error updating {file_path}: {e}")


if __name__ == "__main__":
	directory = input("Enter the directory path with images: ").strip()
	changed_files = optimize_images(directory)

	if changed_files:
		print("\nConverted files:")
		for old, new in changed_files.items():
			print(f"{old} → {new}")

		choice = input("\nDo you want to update references in text files (html, php, js...)? [y/N]: ").strip().lower()
		if choice == "y":
			search_dir = input("Enter directory to search for references: ").strip()
			update_references(search_dir, changed_files)
			print("Reference update complete.")
