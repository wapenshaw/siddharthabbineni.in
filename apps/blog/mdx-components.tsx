import { readFileSync } from 'node:fs'
import path from 'node:path'
import YouTube from 'components/YouTube'
import { imageSize } from 'image-size'
import { youTubeId } from 'lib/format'
import type { MDXComponents } from 'mdx/types'
import { Children, type ComponentProps, isValidElement, useId } from 'react'

/** A post image's size, read from public/ at build, so the page doesn't jump as it loads */
function sizeOf(src: unknown) {
	if (typeof src !== 'string' || !src.startsWith('/')) {
		return {}
	}
	const { width, height } = imageSize(
		readFileSync(path.join(process.cwd(), 'public', decodeURI(src)))
	)
	return { width, height }
}

/** The width of the text column (.prose); a wider image is shown scaled down */
const COLUMN = 680

function picture(props: ComponentProps<'img'>) {
	return (
		<img
			{...sizeOf(props.src)}
			{...props}
			alt={props.alt ?? ''}
			loading="lazy"
		/>
	)
}

/**
 * A scaled-down image opens enlarged on click, with no JavaScript: the button
 * opens a popover, and clicking that or pressing Esc closes it
 */
function ZoomImage(props: ComponentProps<'img'>) {
	const id = useId()
	const img = picture(props)
	if (!(Number(img.props.width) > COLUMN)) {
		return img
	}
	return (
		<>
			<button type="button" className="zoom" popoverTarget={id}>
				{img}
			</button>
			<span className="zoomed" id={id} popover="auto">
				<button type="button" popoverTarget={id} popoverTargetAction="hide">
					{img}
				</button>
			</span>
		</>
	)
}

/** Required by @next/mdx. Post styles live in app/globals.css (.prose) */
const components: MDXComponents = {
	img: ZoomImage,
	// [▶ Title](youtube link) embeds the video; other links stay links
	a: (props) => {
		const label = typeof props.children === 'string' ? props.children : ''
		const id = label.startsWith('▶') ? youTubeId(props.href) : undefined
		if (id) {
			return (
				<YouTube id={id} title={label.replace(/^▶\s*/, '') || 'Video'} />
			)
		}
		// a linked image keeps its link: a zoom button can't sit inside one
		return (
			<a {...props}>
				{Children.map(props.children, (child) =>
					isValidElement<ComponentProps<'img'>>(child) &&
					child.type === ZoomImage
						? picture(child.props)
						: child
				)}
			</a>
		)
	},
}

export function useMDXComponents(): MDXComponents {
	return components
}
