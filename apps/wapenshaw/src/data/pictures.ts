import type { ImageMetadata } from 'astro'

const files = import.meta.glob<ImageMetadata>('../assets/*.webp', {
	eager: true,
	import: 'default',
})

/** A picture in src/assets, by its name without ".webp". */
export function picture(name: string): ImageMetadata {
	const file = files[`../assets/${name}.webp`]
	if (!file) {
		throw new Error(`There is no src/assets/${name}.webp`)
	}
	return file
}
