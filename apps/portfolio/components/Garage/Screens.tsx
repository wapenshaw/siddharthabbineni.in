'use client'

import { CaretLeft, CaretRight, X } from '@phosphor-icons/react/ssr'
import type { Screen } from 'config/quests'
import { useRef, useState } from 'react'
import styles from './Screens.module.css'

/**
 * An app's windows: the front screen, with the others small beside it. Phones
 * and tablets show only the front screen. Each one opens the viewer, which has
 * them all, as large as they fit.
 */
export default function Screens({
	app,
	screens,
}: {
	app: string
	screens: Screen[]
}) {
	const dialog = useRef<HTMLDialogElement>(null)
	/** The one in the viewer; null until it is first opened, so nothing large loads before */
	const [at, setAt] = useState<number | null>(null)
	const current = at === null ? undefined : screens[at]

	const open = (i: number) => {
		setAt(i)
		dialog.current?.showModal()
	}
	const step = (by: number) =>
		setAt((i) => ((i ?? 0) + by + screens.length) % screens.length)

	return (
		<>
			<div className={styles.screens}>
				{screens.map((screen, i) => (
					<button
						key={screen.file}
						type="button"
						className={styles.open}
						onClick={() => open(i)}
						aria-label={`${app}: ${screen.caption}. Show it larger`}
						title={screen.caption}
					>
						<Picture screen={screen} small />
					</button>
				))}
			</div>
			<dialog
				ref={dialog}
				className={styles.viewer}
				aria-label={`${app} screenshots`}
				onKeyDown={(e) => {
					if (e.key === 'ArrowLeft') {
						step(-1)
					} else if (e.key === 'ArrowRight') {
						step(1)
					}
				}}
				onClick={(e) => {
					// A click on the backdrop lands on the dialog element itself
					if (e.target === e.currentTarget) {
						dialog.current?.close()
					}
				}}
			>
				{current && (
					<div className={styles.frame}>
						<div className={styles.bar}>
							<p aria-live="polite">
								<b>{app}</b>
								<span>{current.caption}</span>
							</p>
							<button
								type="button"
								className="btn sl"
								onClick={() => step(-1)}
								aria-label="Previous screenshot"
							>
								<CaretLeft weight="bold" aria-hidden="true" />
							</button>
							<button
								type="button"
								className="btn sl"
								onClick={() => step(1)}
								aria-label="Next screenshot"
							>
								<CaretRight weight="bold" aria-hidden="true" />
							</button>
							<button
								type="button"
								className="btn btn-carbon sl"
								onClick={() => dialog.current?.close()}
								aria-label="Close"
							>
								<X weight="bold" aria-hidden="true" />
							</button>
						</div>
						<div className={styles.stage}>
							<Picture key={current.file} screen={current} />
						</div>
					</div>
				)}
			</dialog>
		</>
	)
}

/** In the page's colour mode. The other mode's picture is hidden, and lazy, so it never loads */
function Picture({ screen, small }: { screen: Screen; small?: boolean }) {
	return (['light', 'dark'] as const).map((mode) => (
		<img
			key={mode}
			className={styles[mode]}
			src={`/garage/${screen.file}-${mode}${small ? '-640' : ''}.webp`}
			alt={small ? '' : screen.caption}
			width={screen.width}
			height={screen.height}
			loading="lazy"
		/>
	))
}
