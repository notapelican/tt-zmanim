/**
 * Front-end timesheet generator ([ttcc_generator]).
 *
 * A deliberately small sibling of the wp-admin dashboard editor: pick a week (or
 * a run of weeks), optionally adjust minyan times / add lines & notes, then
 * export a PDF, an image, or the WhatsApp broadcast text.
 *
 * Same contract as the admin editor — the engine (via the sheet service) owns
 * every time; this UI only records overrides keyed by rule_id (edit / suppress /
 * add) plus block-level note edits, and asks the service to re-render. It never
 * computes or re-rounds a time. Styling is not exposed at all: the server
 * applies the site's house design, and the only choice here is Classic vs Modern.
 *
 * Override keys are block-scoped ("week:<sunday>|<rule_id>"), so edits survive a
 * change of range — an edit only ever applies to its own week.
 *
 * Saving is per week and shared: whoever opens a week starts from its saved
 * edits. state.overrides is what is on screen, state.saved what the server holds,
 * and the difference between them (changes()) is all that a save sends.
 *
 * An edit redoes only what it touched: its block in the editor, its page in the
 * preview. The share images take the service a real render each, so while the
 * editor is open the preview is the live sheet and none are requested.
 */
( function () {
	'use strict';

	var D = window.TTCCDayTimes;
	var FRESH_MS = 60000;          // how long a loaded week is trusted before asking again
	var KEEP = 12;                 // previews / share images held for going back and forth

	var PAGE_W = 794;              // A4 width at 96dpi; the sheet HTML is fixed-width.
	var FIT_MIN = 260, FIT_MAX = 900;
	// "Fit" means the whole sheet on screen, so it is bounded by the window as
	// well as by the pane: the budget is the window less whatever card chrome sits
	// above the sheet (its heading and the preview bar) and a little room at the
	// foot. Measured against the card rather than the window, so it does not move
	// with the scroll position. FIT_MIN_H stops a short window shrinking the sheet
	// to nothing.
	var FIT_SLACK = 28, FIT_MIN_H = 320;
	var DEBOUNCE_MS = 400;

	// Which preview the generator opens on. The tall 3:4 share image is what
	// most sheets are actually sent as, so it is the default rather than the
	// printed A4 sheet; the "Sheet" button is one click away and is still what
	// the PDF download gives. Keep in step with the aria-pressed default in
	// class-ttcc-generator.php's preview bar.
	var DEFAULT_VIEW = 'portrait';

	// Share-image canvases, in the service's own units (see service/raster.py —
	// _SQUARE and _PORTRAIT_W/H). Only used to reserve the right aspect box while
	// the picture loads; the picture itself is the service's real render.
	var CANVAS = { square: [ 1080, 1080 ], portrait: [ 1080, 1440 ] };
	var PAGE_GAP = 10;             // gap decorate() puts between stacked pages

	function el( tag, cls, text ) {
		var n = document.createElement( tag );
		if ( cls ) { n.className = cls; }
		if ( undefined !== text && null !== text ) { n.textContent = text; }
		return n;
	}
	function pad( n ) { return ( n < 10 ? '0' : '' ) + n; }
	function isoOf( d ) { return d.getFullYear() + '-' + pad( d.getMonth() + 1 ) + '-' + pad( d.getDate() ); }
	function addDays( iso, n ) {
		var d = new Date( iso + 'T00:00:00' );
		d.setDate( d.getDate() + n );
		return isoOf( d );
	}
	/** A valid ISO date, unchanged — the start need not be a Sunday. */
	function dayOf( iso ) {
		var d = new Date( iso + 'T00:00:00' );
		return isNaN( d.getTime() ) ? '' : isoOf( d );
	}
	function currentSunday() {
		var d = new Date();
		d.setDate( d.getDate() - d.getDay() );
		return isoOf( d );
	}
	function sundayOf( iso ) {
		return addDays( iso, -new Date( iso + 'T00:00:00' ).getDay() );
	}
	/** The week an override key belongs to: "day:2026-09-20|x" -> its Sunday. */
	function keyWeek( key ) {
		var at = key.indexOf( ':' ) + 1;
		return sundayOf( key.slice( at, at + 10 ) );
	}
	/** JSON with sorted keys, so two edits compare by content. */
	function stable( v ) {
		if ( ! v || 'object' !== typeof v ) { return JSON.stringify( undefined === v ? null : v ); }
		if ( Array.isArray( v ) ) { return '[' + v.map( stable ).join() + ']'; }
		return '{' + Object.keys( v ).sort().map( function ( k ) {
			return JSON.stringify( k ) + ':' + stable( v[ k ] );
		} ).join() + '}';
	}
	/** "2026-08-02" -> "2 Aug 2026" (locale-formatted where available). */
	function prettyDate( iso ) {
		var d = new Date( iso + 'T00:00:00' );
		if ( isNaN( d.getTime() ) ) { return iso; }
		try {
			return d.toLocaleDateString( undefined, { day: 'numeric', month: 'short', year: 'numeric' } );
		} catch ( e ) {
			return iso;
		}
	}

	function boot( root, cfg ) {
		var state = {
			start: dayOf( cfg.sunday ) || currentSunday(),
			weeks: Math.max( 1, Math.min( 6, parseInt( cfg.weeks, 10 ) || 1 ) ),  // keep in step with MAX_WEEKS
			template: ( 'modern' === cfg.template ) ? 'modern' : 'classic',
			layout: '',          // '' = weekly pages | 'flow' = one-page (Tishrei)
			overrides: { lines: {}, notes: {} },
			originalNotes: {},   // blockKey -> notes as the engine calculated them
			hiddenLines: {},     // override key -> the entry that was hidden (so it can come back)
			calculated: {},      // blockKey -> its lines before any edit
			schoolBase: {},      // blockKey -> school-holiday days before any edit
			apart: {},           // "blockKey|label" -> days given their own row
			saved: {},           // Sunday -> { rec: saved record or null, at: when loaded }
			saving: false,
			previews: {},        // payload -> { data, at }
			html: '',            // the document now in the preview iframe
			htmlReady: false,
			viewBefore: '',      // the view to go back to when the editor closes
			doc: null,
			busy: 0,
			editing: false,
			view: DEFAULT_VIEW,  // 'sheet' | 'square' | 'portrait'
			images: {},          // cache key -> { url, at } of a rendered share image
			zoom: { mode: 'fit', scale: 1 }
		};

		var q = function ( sel ) { return root.querySelector( sel ); };
		var qa = function ( sel ) { return Array.prototype.slice.call( root.querySelectorAll( sel ) ); };
		var ui = {
			start: q( '[data-role="start"]' ),
			summary: q( '[data-role="summary"]' ),
			status: q( '[data-role="status"]' ),
			alert: q( '[data-role="alert"]' ),
			editor: q( '[data-role="editor"]' ),
			editorBody: q( '[data-role="editor-body"]' ),
			editToggle: q( '[data-role="edit-toggle"]' ),
			reset: q( '[data-role="reset"]' ),
			savebar: q( '[data-role="savebar"]' ),
			saveState: q( '[data-role="save-state"]' ),
			save: q( '[data-role="save"]' ),
			discard: q( '[data-role="discard"]' ),
			savedToggle: q( '[data-role="saved-toggle"]' ),
			savedList: q( '[data-role="saved-list"]' ),
			scheduleHint: q( '[data-role="schedule-hint"]' ),
			frame: q( '[data-role="frame"]' ),
			preview: q( '[data-role="preview"]' ),
			image: q( '[data-role="image"]' ),
			zoomVal: q( '[data-role="zoom-val"]' ),
			previewBar: root.querySelector( '.tg-preview-bar' ),
			card: root.querySelector( '.tg-card' ),
			previewPane: root.querySelector( '.tg-preview-pane' ),
			foot: root.querySelector( '.tg-foot' ),
			engine: q( '[data-role="engine"]' ),
			pagesNote: q( '[data-role="pages-note"]' ),
			wa: q( '[data-role="wa"]' ),
			waText: q( '[data-role="wa-text"]' ),
			waStatus: q( '[data-role="wa-status"]' ),
			waOpen: q( '[data-role="wa-open"]' )
		};

		// --- plumbing -------------------------------------------------------

		function api( path, body ) {
			var headers = { 'Content-Type': 'application/json' };
			if ( cfg.nonce ) { headers['X-WP-Nonce'] = cfg.nonce; }
			return fetch( cfg.restUrl + path, {
				method: 'POST',
				headers: headers,
				credentials: 'same-origin',
				body: JSON.stringify( body )
			} ).then( function ( res ) {
				return res.json().catch( function () { return null; } ).then( function ( data ) {
					if ( ! res.ok ) {
						var err = new Error( ( data && ( data.message || data.detail ) ) || ( 'HTTP ' + res.status ) );
						err.status = res.status;
						throw err;
					}
					return data;
				} );
			} );
		}

		/**
		 * Note entries left empty by toggling a checkbox back and forth are pruned:
		 * an empty edit set is the same as no edit, and sending one would defeat
		 * the server's cache of unedited sheets.
		 */
		function noteEdits() {
			var notes = {};
			Object.keys( state.overrides.notes ).forEach( function ( key ) {
				var e = state.overrides.notes[ key ];
				var added = ( e.added || [] ).filter( function ( t ) { return t && t.trim(); } );
				if ( ( e.removed || [] ).length || added.length ) {
					notes[ key ] = { removed: e.removed || [], added: added };
				}
			} );
			return notes;
		}

		function onlyWeeks( map, weeks ) {
			var out = {};
			Object.keys( map ).forEach( function ( key ) {
				if ( -1 !== weeks.indexOf( keyWeek( key ) ) ) { out[ key ] = map[ key ]; }
			} );
			return out;
		}

		/** The Sundays of the weeks on the sheet. */
		function rangeWeeks() {
			var out = [], week = sundayOf( state.start ), i;
			for ( i = 0; i < state.weeks; i++ ) { out.push( addDays( week, i * 7 ) ); }
			return out;
		}

		/**
		 * What to send. `known` lists the weeks whose edits this page already holds;
		 * the server starts any other week from its saved edits and returns them.
		 * A week loaded a while ago with nothing unsaved is asked for again, so a
		 * colleague's save shows up — except for an export, which must be exactly
		 * what is on screen (`asShown`).
		 */
		function payload( asShown ) {
			var known = rangeWeeks().filter( function ( week ) {
				var s = state.saved[ week ];
				return s && ( asShown || Date.now() - s.at < FRESH_MS || dirtyWeeks()[ week ] );
			} );
			return {
				start: state.start,
				weeks: state.weeks,
				template: state.template,
				layout: state.layout,
				known: known,
				overrides: {
					lines: onlyWeeks( state.overrides.lines, known ),
					notes: onlyWeeks( noteEdits(), known )
				}
			};
		}

		// --- saved weeks ----------------------------------------------------

		/** Unsaved changes: every edit that differs from what is saved, null = undone. */
		function changes() {
			var out = { lines: {}, notes: {} };
			var mine = { lines: state.overrides.lines, notes: noteEdits() };
			[ 'lines', 'notes' ].forEach( function ( part ) {
				var held = {};
				Object.keys( state.saved ).forEach( function ( week ) {
					var rec = state.saved[ week ].rec;
					if ( rec ) { Object.assign( held, rec[ part ] ); }
				} );
				Object.keys( Object.assign( {}, held, mine[ part ] ) ).forEach( function ( key ) {
					if ( stable( mine[ part ][ key ] ) !== stable( held[ key ] ) ) {
						out[ part ][ key ] = mine[ part ][ key ] || null;
					}
				} );
			} );
			return out;
		}

		function changeCount( c ) {
			return Object.keys( c.lines ).length + Object.keys( c.notes ).length;
		}

		function dirtyWeeks() {
			var c = changes(), out = {};
			Object.keys( c.lines ).concat( Object.keys( c.notes ) ).forEach( function ( key ) {
				out[ keyWeek( key ) ] = true;
			} );
			return out;
		}

		/**
		 * Take in a week as the server holds it. An edit made here and not saved
		 * stays; everything else follows the server. `sent` is what a save just
		 * sent, which counts as saved. Returns true if anything on screen moved.
		 */
		function adopt( week, rec, sent ) {
			var before = state.saved[ week ] && state.saved[ week ].rec;
			var moved = false;
			[ 'lines', 'notes' ].forEach( function ( part ) {
				var mine = ( 'notes' === part ) ? noteEdits() : state.overrides.lines;
				var was = ( before && before[ part ] ) || {};
				var now = ( rec && rec[ part ] ) || {};
				Object.keys( Object.assign( {}, was, now, onlyWeeks( mine, [ week ] ) ) ).forEach( function ( key ) {
					var here = stable( mine[ key ] );
					var ours = sent && key in sent[ part ];
					if ( here !== stable( was[ key ] ) && ! ( ours && here === stable( sent[ part ][ key ] ) ) ) { return; }
					if ( here === stable( now[ key ] ) ) { return; }
					moved = true;
					// A copy: the editor changes these in place.
					if ( now[ key ] ) { state.overrides[ part ][ key ] = JSON.parse( JSON.stringify( now[ key ] ) ); }
					else { delete state.overrides[ part ][ key ]; }
				} );
			} );
			state.saved[ week ] = { rec: rec || null, at: Date.now() };
			return moved;
		}

		/** "2026-12-27 14:05:09" (site time) -> "27 Dec 2026, 14:05". */
		function savedLabel( rec ) {
			var text = cfg.i18n.savedAt.replace( '%s', prettyDate( rec.at.slice( 0, 10 ) ) + ', ' + rec.at.slice( 11, 16 ) );
			return rec.by ? text + ' ' + cfg.i18n.savedBy.replace( '%s', rec.by ) : text;
		}

		function syncSave() {
			var n = changeCount( changes() );
			var last = null;
			rangeWeeks().forEach( function ( week ) {
				var rec = state.saved[ week ] && state.saved[ week ].rec;
				if ( rec && ( ! last || rec.at > last.at ) ) { last = rec; }
			} );
			ui.save.hidden = ui.discard.hidden = ! n;
			ui.save.disabled = ui.discard.disabled = state.saving;
			ui.savebar.hidden = ! n && ! last;
			ui.savebar.classList.toggle( 'is-dirty', n > 0 );
			ui.saveState.textContent = state.saving ? cfg.i18n.saving
				: n ? cfg.i18n.unsaved.replace( '%d', n )
				: last ? savedLabel( last ) : '';
			ui.reset.hidden = ! hasEdits();
		}

		function save() {
			var sent = changes();
			if ( state.saving || ! changeCount( sent ) ) { return; }
			state.saving = true;
			syncSave();
			api( '/save', { changes: sent } ).then( function ( data ) {
				var moved = false;
				Object.keys( data.saved || {} ).forEach( function ( week ) {
					if ( adopt( week, data.saved[ week ], sent ) ) { moved = true; }
				} );
				state.saving = false;
				clearFail();
				syncSave();
				if ( ! ui.savedList.hidden ) { loadSavedList(); }
				// The sheet on screen is already the saved one, unless somebody
				// else's changes to the same week came back with it.
				if ( moved ) { refresh(); } else if ( state.editing ) { buildEditor(); }
			} ).catch( function ( e ) {
				state.saving = false;
				syncSave();
				fail( ( 429 === e.status ? cfg.i18n.throttled : cfg.i18n.saveFailed ) + ' ' + e.message );
			} );
		}

		/** Replace one week's edits outright (discard, an earlier version). */
		function setWeek( week, edits ) {
			[ 'lines', 'notes' ].forEach( function ( part ) {
				Object.keys( onlyWeeks( state.overrides[ part ], [ week ] ) ).forEach( function ( key ) {
					delete state.overrides[ part ][ key ];
				} );
				Object.assign( state.overrides[ part ], JSON.parse( JSON.stringify( ( edits && edits[ part ] ) || {} ) ) );
			} );
			Object.keys( state.apart ).forEach( function ( key ) {
				if ( keyWeek( key ) === week ) { delete state.apart[ key ]; }
			} );
		}

		function discard() {
			if ( ! window.confirm( cfg.i18n.confirmDiscard ) ) { return; }
			Object.keys( dirtyWeeks() ).forEach( function ( week ) {
				setWeek( week, state.saved[ week ] && state.saved[ week ].rec );
			} );
			edited();
			refresh();
		}

		function versionPicker( week, rec ) {
			var sel = el( 'select', 'tg-versions' );
			sel.setAttribute( 'aria-label', cfg.i18n.versions );
			sel.appendChild( el( 'option', '', cfg.i18n.versions ) );
			rec.versions.forEach( function ( v ) {
				var o = el( 'option', '', savedLabel( v ) + ' · ' + cfg.i18n.changeCount.replace( '%d', v.count ) );
				o.value = v.rev;
				sel.appendChild( o );
			} );
			sel.addEventListener( 'change', function () {
				var rev = parseInt( sel.value, 10 );
				sel.selectedIndex = 0;
				if ( ! rev ) { return; }
				api( '/version', { week: week, rev: rev } ).then( function ( data ) {
					setWeek( week, data );
					edited();
					refresh();
					say( cfg.i18n.versionLoaded );
				} ).catch( function ( e ) { fail( cfg.i18n.versionFailed + ' ' + e.message ); } );
			} );
			return sel;
		}

		function loadSavedList() {
			api( '/saved', {} ).then( function ( data ) {
				ui.savedList.innerHTML = '';
				if ( ! data.weeks.length ) {
					ui.savedList.appendChild( el( 'p', 'tg-saved-none', cfg.i18n.noSaved ) );
				}
				data.weeks.forEach( function ( w ) {
					var b = el( 'button', 'tg-saved-week' );
					b.type = 'button';
					b.appendChild( el( 'b', '', prettyDate( w.week ) + ' – ' + prettyDate( addDays( w.week, 6 ) ) ) );
					b.appendChild( el( 'span', '', cfg.i18n.changeCount.replace( '%d', w.count ) + ' · ' + savedLabel( w ) ) );
					b.addEventListener( 'click', function () {
						state.start = w.week;
						state.weeks = 1;
						syncControls();
						refresh();
					} );
					ui.savedList.appendChild( b );
				} );
			} ).catch( function ( e ) { fail( e.message ); } );
		}

		function setBusy( on, message ) {
			state.busy += on ? 1 : -1;
			if ( state.busy < 0 ) { state.busy = 0; }
			var busy = state.busy > 0;
			ui.status.textContent = busy ? ( message || cfg.i18n.working ) : '';
			ui.status.className = 'tg-status' + ( busy ? ' is-busy' : '' );
			qa( '[data-busy-disable]' ).forEach( function ( b ) { b.disabled = busy; } );
		}

		function say( message ) {
			ui.status.className = 'tg-status';
			ui.status.textContent = message || '';
		}

		function fail( message ) {
			ui.alert.hidden = false;
			ui.alert.textContent = message;
		}
		function clearFail() {
			ui.alert.hidden = true;
			ui.alert.textContent = '';
		}

		/** Does anything on this sheet differ from the calculated one? */
		function hasEdits() {
			var weeks = rangeWeeks();
			return Object.keys( onlyWeeks( state.overrides.lines, weeks ) ).length > 0 ||
				Object.keys( onlyWeeks( noteEdits(), weeks ) ).length > 0;
		}

		/** After any change to the edits: the live sheet, not a stale picture. */
		function edited() {
			if ( state.editing && 'sheet' !== state.view ) { setView( 'sheet' ); }
			syncSave();
		}

		// --- range ----------------------------------------------------------

		// A range always ends on a Shabbos. The start may be any weekday, in
		// which case the first week is short: the engine clips it and prints
		// nothing for the days before (see RENDERER-CONTRACT first_day).
		function endDate() {
			var dow = new Date( state.start + 'T00:00:00' ).getDay();  // 0 Sun .. 6 Shabbos
			return addDays( state.start, ( 6 - dow ) + ( state.weeks - 1 ) * 7 );
		}

		function weekTitle( block ) { return block.parsha || block.title || ''; }

		function updateSummary() {
			var range = prettyDate( state.start ) + ' – ' + prettyDate( endDate() );
			var span = state.weeks + ' ' + ( 1 === state.weeks ? cfg.i18n.week : cfg.i18n.weeks );
			var parshios = '';
			if ( state.doc && state.doc.blocks ) {
				var wk = state.doc.blocks.filter( function ( b ) { return 'week' === b.type; } );
				if ( wk.length ) {
					var first = weekTitle( wk[0] ), last = weekTitle( wk[ wk.length - 1 ] );
					// A yom-tov fortnight can repeat one parsha — don't print "X → X".
					parshios = ( wk.length > 1 && first && last && first !== last ) ? ( first + ' → ' + last ) : first;
				}
			}
			ui.summary.innerHTML = '';
			if ( parshios ) {
				ui.summary.appendChild( el( 'b', '', parshios ) );
				ui.summary.appendChild( document.createTextNode( ' · ' ) );
			}
			ui.summary.appendChild( document.createTextNode( span + ' · ' + range ) );
		}

		function syncControls() {
			ui.start.value = state.start;
			qa( '[data-weeks]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( parseInt( b.dataset.weeks, 10 ) === state.weeks ) );
			} );
			qa( '[data-style]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( b.dataset.style === state.template ) );
			} );
			qa( '[data-layout]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( b.dataset.layout === state.layout ) );
			} );
			ui.editToggle.setAttribute( 'aria-expanded', String( state.editing ) );
			ui.editToggle.textContent = state.editing ? cfg.i18n.hideEditor : cfg.i18n.showEditor;
			syncSchedule();
			syncSave();
			updateSummary();
		}

		// --- preview --------------------------------------------------------

		function frameDoc() {
			try { return ui.preview.contentDocument; } catch ( e ) { return null; }
		}

		/**
		 * The square (WhatsApp) image covers one printed sheet, so when a range
		 * fills more than one, say so rather than letting the download quietly
		 * drop the rest. The rendered preview is the authority on how many pages
		 * the layout produced.
		 */
		function updatePagesNote() {
			var doc = frameDoc();
			var pages = doc ? doc.querySelectorAll( '.page' ).length : 0;
			var note = ui.pagesNote;
			if ( ! note ) { return; }
			if ( pages > 1 ) {
				note.textContent = cfg.i18n.squarePartial.replace( '%d', pages );
				note.hidden = false;
			} else {
				note.hidden = true;
			}
		}

		/**
		 * Sheet-view geometry: the stacked pages' full height, the height to show
		 * once the last page's unused paper is trimmed, and how far to lift the
		 * document so the box hugs the sheet at the head too.
		 *
		 * The page centres a block that cannot fill it, so the leftover paper is
		 * split above and below. Cropping only the foot would leave a lopsided gap
		 * at the head, so with a single page (the usual case) the document rides up
		 * by the top half. A multi-page stack cannot ride up — the crop would land
		 * mid-document — so there the head keeps its share.
		 */
		function sheetMetrics() {
			var doc = frameDoc();
			var a4 = Math.round( PAGE_W * 297 / 210 );
			if ( ! doc ) { return { full: a4, height: a4, shift: 0 }; }
			var pages = doc.querySelectorAll( '.page' );
			// Sum the page boxes rather than reading scrollHeight: the iframe's own
			// height is set from this number, and the document is at least as tall
			// as its viewport — measuring it back would ratchet upwards on every fit.
			var full = 0, i;
			for ( i = 0; i < pages.length; i++ ) { full += pages[ i ].offsetHeight; }
			full += PAGE_GAP * Math.max( 0, pages.length - 1 );   // decorate()'s separation
			if ( ! full ) {
				full = Math.max(
					doc.documentElement ? doc.documentElement.scrollHeight : 0,
					doc.body ? doc.body.scrollHeight : 0
				);
			}
			var last = pages.length ? pages[ pages.length - 1 ] : null;
			var margin = last ? last.querySelector( '.page-margin' ) : null;
			var content = last ? last.querySelector( '.page-content' ) : null;
			if ( ! last || ! margin || ! content ) { return { full: full, height: full, shift: 0 }; }

			// .page-margin is inset equally on all four sides, so its offsetTop is
			// the print border. .page-content carries the fit transform, hence its
			// client rect: the gap between the two tops is the centring slack.
			var mRect = margin.getBoundingClientRect();
			var cRect = content.getBoundingClientRect();
			var border = margin.offsetTop;
			var offset = Math.max( 0, Math.round( cRect.top - mRect.top ) );
			var used = border + offset + Math.round( cRect.height ) + border;
			var trim = Math.max( 0, last.offsetHeight - used );
			var shift = ( 1 === pages.length ) ? offset : 0;
			return { full: full, height: Math.max( 240, full - trim - shift ), shift: shift };
		}

		/** Stack the A4 pages with a little separation; no inner scrollbars. */
		function decorate() {
			var doc = frameDoc();
			if ( ! doc || ! doc.head ) { return; }
			var st = doc.getElementById( 'ttcc-gen-style' );
			if ( ! st ) {
				st = doc.createElement( 'style' );
				st.id = 'ttcc-gen-style';
				doc.head.appendChild( st );
			}
			st.textContent = 'html,body{overflow:hidden!important;background:#fff;}' +
				'.page{margin:0 auto ' + PAGE_GAP + 'px;box-shadow:0 0 0 1px rgba(20,29,51,.10);}' +
				'.page:last-child{margin-bottom:0;}';
		}

		/** Natural pixel size of whatever the pane is showing. */
		function naturalSize( metrics ) {
			if ( 'square' === state.view ) { return { w: CANVAS.square[0], h: CANVAS.square[1] }; }
			if ( 'portrait' === state.view ) { return { w: CANVAS.portrait[0], h: CANVAS.portrait[1] }; }
			return { w: PAGE_W, h: ( metrics || sheetMetrics() ).height };
		}

		function scale( nat ) {
			nat = nat || naturalSize();
			if ( 'fit' !== state.zoom.mode ) { return state.zoom.scale; }
			var pane = ui.frame.parentNode;
			var avail = ( ( pane && ( pane.clientWidth || pane.offsetWidth ) ) || nat.w ) - 4;
			// Never wider than the pane: on a phone the pane is narrower than
			// FIT_MIN, and a floor there would clip the right edge.
			var target = Math.min( avail, Math.max( FIT_MIN, Math.min( FIT_MAX, avail ) ) );
			var s = target / nat.w;
			// ...and, on the wide layout, no taller than the window. There the
			// controls sit beside the sheet and the whole card is meant to land
			// inside the window; without this a wide pane scales an A4 sheet up
			// past the height of any laptop screen (900px wide is 1236 tall) and
			// the foot of the sheet, which is where the Shabbos times are, could
			// only be reached by scrolling.
			//
			// Stacked (narrow) is deliberately left alone: there the page scrolls,
			// fitting the width is the right answer, and ~640px of stacked chrome
			// would otherwise squeeze the sheet down to a stamp. 901px matches the
			// breakpoint in generator.css that turns the layout side-by-side.
			var vh = document.documentElement.clientHeight || window.innerHeight || 0;
			if ( vh && window.matchMedia && window.matchMedia( '(min-width: 901px)' ).matches ) {
				var room = Math.max(
					FIT_MIN_H, vh - siteAbove( vh ) - chromeAbove() - chromeBelow()
				);
				s = Math.min( s, room / nat.h );
			}
			return Math.max( 0.15, s );
		}

		/**
		 * Card chrome above the sheet, in px: the heading and the preview bar. Both
		 * rects move together with the page, so the difference does not depend on
		 * where the visitor has scrolled to — the fit is stable, and sizing against
		 * it means the whole card lands inside the window rather than just the
		 * sheet.
		 */
		function chromeAbove() {
			var card = ui.card, frame = ui.frame;
			if ( ! card || ! frame ) { return ui.previewBar ? ui.previewBar.offsetHeight : 0; }
			return Math.max( 0, Math.round(
				frame.getBoundingClientRect().top - card.getBoundingClientRect().top
			) );
		}

		/**
		 * And what the SITE puts above the card — the admin bar, the theme's header,
		 * whatever the page has before the shortcode. Measured from the top of the
		 * document, not the window, so it does not change as the visitor scrolls.
		 *
		 * Without this the sheet is sized to the window but then pushed down the
		 * page by the header, and the foot of it lands just past the bottom edge —
		 * which is exactly what the site header did on ttcc.org.au: the sheet fitted
		 * on paper and still had its last line cut off on screen.
		 *
		 * Capped, because a theme with a full-height hero would otherwise starve the
		 * sheet: past that point the page simply has to scroll a little.
		 */
		function siteAbove( vh ) {
			var card = ui.card;
			if ( ! card ) { return 0; }
			var scrolled = window.pageYOffset || document.documentElement.scrollTop || 0;
			var top = card.getBoundingClientRect().top + scrolled;
			return Math.max( 0, Math.min( Math.round( top ), Math.round( vh * 0.35 ) ) );
		}

		/**
		 * And what sits below it: the preview pane's own bottom padding plus the
		 * card's footnote.
		 *
		 * Deliberately NOT measured as card.bottom - frame.bottom. The sidebar is
		 * often the taller of the two columns, so that difference includes its
		 * overhang — which made the budget shrink the sheet, which did not shorten
		 * the card at all (the sidebar still set its height), which shrank the
		 * sheet again, down to the floor. These two are the only things the sheet
		 * actually has to share its column with.
		 */
		function chromeBelow() {
			var pad = 0, foot = 0;
			if ( ui.previewPane ) {
				pad = parseFloat( getComputedStyle( ui.previewPane ).paddingBottom ) || 0;
			}
			if ( ui.foot ) { foot = ui.foot.offsetHeight || 0; }
			return Math.max( FIT_SLACK, Math.round( pad + foot + 8 ) );
		}

		function fit() {
			var metrics = ( 'sheet' === state.view ) ? sheetMetrics() : null;
			var nat = naturalSize( metrics ), s = scale( nat );
			if ( metrics ) {
				// The iframe holds the whole document (so nothing scrolls inside it)
				// and is lifted under the frame's crop.
				ui.preview.style.width = nat.w + 'px';
				ui.preview.style.height = metrics.full + 'px';
				ui.preview.style.transformOrigin = 'top left';
				ui.preview.style.transform = 'scale(' + s + ')';
				ui.preview.style.marginTop = ( -metrics.shift * s ) + 'px';
			}
			// floor, not ceil: a sub-pixel overshoot would put a scrollbar under a
			// preview that is meant to be exactly fitted.
			ui.frame.style.width = Math.floor( nat.w * s ) + 'px';
			ui.frame.style.height = Math.floor( nat.h * s ) + 'px';
			ui.zoomVal.textContent = Math.round( s * 100 ) + '%';
		}

		/**
		 * The sheet's own fit-to-page script settles asynchronously — after web
		 * fonts load, and again whenever the iframe changes size, which includes
		 * it being shown after a share-image view (0x0 -> full size). Re-measure
		 * once it flags data-ttcc-fitted. No-op unless the sheet is the view on
		 * show: parked at display:none it measures nothing and never flags.
		 */
		function settleSheet() {
			if ( 'sheet' !== state.view ) { return; }
			var tries = 0;
			( function settle() {
				if ( 'sheet' !== state.view ) { return; }
				var doc = frameDoc();
				if ( doc && doc.documentElement && '1' === doc.documentElement.getAttribute( 'data-ttcc-fitted' ) ) {
					decorate();
					fit();
				} else if ( tries++ < 40 ) {
					setTimeout( settle, 100 );
				}
			} )();
		}

		/**
		 * Replace only the pages that changed. Reloading the document for every
		 * edit blanks the preview and re-fetches its fonts; when the new sheet has
		 * the same shell and number of pages, the changed ones are swapped in and
		 * the sheet's own fit pass is run again. Returns false if it has to reload.
		 */
		function patchHtml( html ) {
			var doc = frameDoc(), win = ui.preview.contentWindow;
			if ( ! state.htmlReady || ! doc || ! win || 'function' !== typeof win.ttccFit ) { return false; }
			var parser = new DOMParser();
			var was = parser.parseFromString( state.html, 'text/html' );
			var now = parser.parseFromString( html, 'text/html' );
			var a = was.querySelectorAll( '.page' ), b = now.querySelectorAll( '.page' );
			var live = doc.querySelectorAll( '.page' );
			if ( ! b.length || a.length !== b.length || live.length !== b.length ) { return false; }
			var swap = [], i;
			for ( i = 0; i < b.length; i++ ) {
				if ( a[ i ].outerHTML !== b[ i ].outerHTML ) { swap.push( [ live[ i ], doc.importNode( b[ i ], true ) ] ); }
				a[ i ].textContent = b[ i ].textContent = '';
			}
			if ( was.documentElement.outerHTML !== now.documentElement.outerHTML ) { return false; }
			swap.forEach( function ( pair ) { pair[0].parentNode.replaceChild( pair[1], pair[0] ); } );
			if ( swap.length ) { win.ttccFit(); }
			return true;
		}

		function showHtml( html ) {
			if ( html === state.html ) { return; }
			var patched = patchHtml( html );
			state.html = html;
			if ( patched ) {
				fit();
				return;
			}
			state.htmlReady = false;
			ui.preview.setAttribute( 'scrolling', 'no' );
			ui.preview.onload = function () {
				state.htmlReady = true;
				decorate();
				fit();
				updatePagesNote();
				settleSheet();
			};
			ui.preview.srcdoc = html;
		}

		// --- share-image views -----------------------------------------------
		// "Sheet" previews the printed page in an iframe; the other two show the
		// ACTUAL rendered PNG the download would give, fetched through the same
		// export handler — so what is on screen is what gets sent. Renders are
		// cached per sheet+shape (the key is everything that shapes the picture), so
		// switching back and forth costs nothing.

		function imageKey( variant ) { return variant + '|' + stable( payload( true ) ); }

		/** Keep the newest KEEP entries of a cache, none older than `ttl`. */
		function prune( cache, ttl, drop ) {
			Object.keys( cache ).sort( function ( a, b ) { return cache[ b ].at - cache[ a ].at; } )
				.forEach( function ( key, i ) {
					if ( i < KEEP && Date.now() - cache[ key ].at < ttl ) { return; }
					if ( drop ) { drop( cache[ key ] ); }
					delete cache[ key ];
				} );
		}

		function pruneImages() {
			prune( state.images, 10 * FRESH_MS, function ( im ) {
				if ( ui.image.getAttribute( 'src' ) !== im.url ) { URL.revokeObjectURL( im.url ); }
			} );
		}

		/** wp_die() answers with an HTML page; show its words, not its markup. */
		function plainError( html ) {
			var text = String( html || '' ).replace( /<[^>]*>/g, ' ' ).replace( /\s+/g, ' ' ).trim();
			return text.slice( 0, 160 );
		}

		function exportFields( kind, variant, inline ) {
			var body = payload( true );
			var fields = {
				action: cfg.exportAction,
				kind: kind,
				variant: variant || '',
				start: state.start,
				weeks: String( state.weeks ),
				template: state.template,
				layout: state.layout,
				known: JSON.stringify( body.known ),
				overrides: JSON.stringify( body.overrides )
			};
			if ( inline ) { fields.inline = '1'; }
			if ( cfg.exportNonce ) { fields._wpnonce = cfg.exportNonce; }
			return fields;
		}

		function showImage( variant ) {
			pruneImages();
			var key = imageKey( variant );
			if ( state.images[ key ] ) {
				ui.image.src = state.images[ key ].url;
				ui.image.hidden = false;
				fit();
				return;
			}
			var form = new FormData();
			var fields = exportFields( 'png', variant, true );
			Object.keys( fields ).forEach( function ( name ) { form.append( name, fields[ name ] ); } );

			setBusy( true, cfg.i18n.buildingImage );
			fetch( cfg.ajaxUrl, { method: 'POST', body: form, credentials: 'same-origin' } )
				.then( function ( res ) {
					var type = res.headers.get( 'Content-Type' ) || '';
					if ( ! res.ok || 0 !== type.indexOf( 'image/' ) ) {
						return res.text().then( function ( body ) {
							var err = new Error( plainError( body ) || ( 'HTTP ' + res.status ) );
							err.status = res.status;
							throw err;
						} );
					}
					return res.blob();
				} )
				.then( function ( blob ) {
					setBusy( false );
					state.images[ key ] = { url: URL.createObjectURL( blob ), at: Date.now() };
					// Switched away, or the sheet moved on, meanwhile.
					if ( state.view !== variant || key !== imageKey( variant ) ) { return; }
					ui.image.src = state.images[ key ].url;
					ui.image.hidden = false;
					clearFail();
					fit();
				} )
				.catch( function ( e ) {
					setBusy( false );
					if ( state.view !== variant ) { return; }
					fail( ( 429 === e.status ? cfg.i18n.throttled : cfg.i18n.imageFailed ) + ' ' + e.message );
					setView( 'sheet' );
				} );
		}

		/**
		 * Button and panel state for the CURRENT view, with no fetching — so it
		 * is safe to run at boot, before any preview or render exists, to apply
		 * the default view to markup that was served pressed on something else.
		 */
		function syncViewChrome() {
			qa( '[data-view]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( b.dataset.view === state.view ) );
			} );
			var sheet = ( 'sheet' === state.view );
			ui.preview.hidden = ! sheet;
			// Hold the <img> back until it actually has a render, so opening on an
			// image view shows blank-and-busy rather than a flash of alt text.
			ui.image.hidden = sheet || ! ui.image.getAttribute( 'src' );
		}

		function setView( view ) {
			state.view = view;
			syncViewChrome();
			if ( 'sheet' !== view ) {
				showImage( view );
			} else {
				ui.image.removeAttribute( 'src' );
				// Coming back from an image view, the iframe has just gone from
				// display:none to full size, so its fit script is re-running on
				// that resize — wait for it instead of measuring a stale layout.
				settleSheet();
			}
			fit();
		}

		var refreshTimer = null;
		function scheduleRefresh() {
			clearTimeout( refreshTimer );
			refreshTimer = setTimeout( refresh, DEBOUNCE_MS );
		}

		var seq = 0;
		function refresh() {
			clearTimeout( refreshTimer );
			var mine = ++seq;
			var body = payload();
			var key = stable( body );
			prune( state.previews, FRESH_MS );
			// Only when every week on the sheet is one this page holds: otherwise
			// the answer depends on what is saved.
			if ( state.previews[ key ] && body.known.length === state.weeks ) {
				applyPreview( state.previews[ key ].data );
				return Promise.resolve();
			}
			setBusy( true, cfg.i18n.building );
			return api( '/preview', body ).then( function ( data ) {
				setBusy( false );
				// A quick run of changes can land out of order; only the newest wins.
				if ( mine !== seq ) { return; }
				clearFail();
				Object.keys( data.saved || {} ).forEach( function ( week ) {
					adopt( week, data.saved[ week ] );
				} );
				state.previews[ stable( payload() ) ] = { data: data, at: Date.now() };
				applyPreview( data );
			} ).catch( function ( e ) {
				setBusy( false );
				if ( mine !== seq ) { return; }
				fail( ( 429 === e.status ? cfg.i18n.throttled : cfg.i18n.previewFailed ) + ' ' + e.message );
			} );
		}

		function applyPreview( data ) {
			state.doc = data.doc;
			rememberOriginals( data );
			showHtml( data.html );
			if ( 'sheet' !== state.view ) { showImage( state.view ); }
			if ( state.editing ) { buildEditor(); }
			ui.engine.textContent = data.engine_version ? ( 'engine ' + data.engine_version ) : '';
			syncControls();
		}

		// --- editor ---------------------------------------------------------

		function blockKey( b ) {
			return ( 'day' === b.type ) ? ( 'day:' + ( b.date || '' ) ) : ( 'week:' + ( b.civil_start || '' ) );
		}

		function blockLines( bkey ) {
			return Object.keys( state.overrides.lines ).filter( function ( k ) {
				return 0 === k.indexOf( bkey + '|' ) && k !== bkey + '|school_holidays';
			} );
		}

		/**
		 * The calculated state beneath each block's edits. Edits are relative to it
		 * ("hide these notes", "this line, other days"), so the editor needs it —
		 * from the server for an edited block, or the block itself while unedited.
		 */
		function rememberOriginals( data ) {
			var base = data.notes_base || {};
			( data.doc && data.doc.blocks ? data.doc.blocks : [] ).forEach( function ( b ) {
				var key = blockKey( b );
				if ( base[ key ] ) { state.originalNotes[ key ] = base[ key ].slice(); }
				else if ( ! noteEdits()[ key ] ) { state.originalNotes[ key ] = ( b.notes || [] ).slice(); }
				if ( b.calculated ) { state.calculated[ key ] = b.calculated; }
				else if ( ! blockLines( key ).length ) { state.calculated[ key ] = b.entries || []; }
				if ( 'week' === b.type && ! state.overrides.lines[ key + '|school_holidays' ] ) {
					state.schoolBase[ key ] = b.school_holidays || [];
				}
			} );
		}

		function boundWarning( time, bound ) {
			if ( ! bound || ! bound.time || ! time ) { return ''; }
			if ( 'not_before' === bound.direction && time < bound.time ) {
				return cfg.i18n.earlierThan.replace( '%1$s', bound.zman ).replace( '%2$s', bound.time );
			}
			if ( 'not_after' === bound.direction && time > bound.time ) {
				return cfg.i18n.laterThan.replace( '%1$s', bound.zman ).replace( '%2$s', bound.time );
			}
			return '';
		}

		function lineRow( entry, bkey ) {
			var rid = entry.rule_id || '';
			var editable = '' !== rid;
			var key = bkey + '|' + rid;
			var isAdded = ( 0 === rid.indexOf( 'add:' ) );
			var isZman = ( 'zman' === entry.kind );

			function ov() { return state.overrides.lines[ key ] || {}; }
			function setOv( v ) {
				if ( v ) { state.overrides.lines[ key ] = v; } else { delete state.overrides.lines[ key ]; }
				edited();
			}

			var current = ov();
			var row = el( 'div', 'tg-line' );

			var label = el( 'div', 'tg-line-label' );
			label.appendChild( document.createTextNode( entry.label || '' ) );
			if ( entry.day_spec ) {
				label.appendChild( el( 'span', 'tg-line-days', ' ' + entry.day_spec ) );
			}
			// The tag always exists (hidden on a plain calculated line) so an edit
			// can light it up without rebuilding the row.
			var tag = el( 'span', 'tg-tag' );
			if ( 'override' === entry.source ) {
				tag.className = 'tg-tag is-override';
				tag.textContent = cfg.i18n.tagAdjusted;
			} else if ( 'manual' === entry.source ) {
				tag.className = 'tg-tag is-manual';
				tag.textContent = cfg.i18n.tagAdded;
			} else {
				tag.hidden = true;
			}
			label.appendChild( tag );
			row.appendChild( label );

			var time = el( 'input' );
			time.type = 'time';
			time.value = entry.time || '';
			// Astronomical times are never editable; a sentence or a boxed
			// notice (Chanukah) has no time at all — it can only be hidden.
			var noTime = ( 'freetext' === entry.kind || 'notice' === entry.kind );
			time.disabled = isZman || noTime || ! editable;
			time.setAttribute( 'aria-label', ( entry.label || '' ) + ' — ' + cfg.i18n.time );
			if ( noTime ) { time.style.visibility = 'hidden'; }
			else if ( time.disabled ) { time.title = cfg.i18n.tagZman; }
			row.appendChild( time );

			var warn = el( 'div', 'tg-warn' );
			var acts = el( 'div', 'tg-line-acts' );

			/**
			 * Only warn about a halachic bound on a time this visitor typed. The
			 * engine's own lines sometimes sit a minute either side of their bound
			 * by design, and flagging those would read as "you broke something".
			 */
			function showWarning() {
				var msg = ov().time ? boundWarning( time.value, entry.bound ) : '';
				warn.textContent = msg ? ( '⚠ ' + msg ) : '';
			}

			/** A calculated line that has been edited can always be put back. */
			function addRevert() {
				if ( isAdded || acts.querySelector( '[data-revert]' ) ) { return; }
				var revert = el( 'button', 'tg-mini', cfg.i18n.revert );
				revert.type = 'button';
				revert.title = cfg.i18n.revertHint;
				revert.setAttribute( 'data-revert', '1' );
				revert.addEventListener( 'click', function () {
					setOv( null );
					refresh();
				} );
				acts.appendChild( revert );
			}

			time.addEventListener( 'input', function () {
				if ( ! time.value ) { return; }
				var next = Object.assign( {}, ov(), { time: time.value } );
				delete next.suppress;
				setOv( next );
				tag.hidden = false;
				tag.className = 'tg-tag is-override';
				tag.textContent = cfg.i18n.tagAdjusted;
				addRevert();
				showWarning();
				scheduleRefresh();
			} );

			if ( editable && ! isZman ) {
				var toggle = el( 'button', 'tg-mini' + ( isAdded ? ' is-danger' : '' ),
					isAdded ? cfg.i18n.deleteLine : cfg.i18n.removeLine );
				toggle.type = 'button';
				toggle.addEventListener( 'click', function () {
					if ( isAdded ) {
						setOv( null );
					} else {
						// Remember the line: once suppressed it is gone from the
						// engine's output, so the editor has to carry it to offer
						// "restore" (see hiddenLinesGroup).
						state.hiddenLines[ key ] = entry;
						setOv( { suppress: true } );
					}
					refresh();
				} );
				acts.appendChild( toggle );
			}

			if ( current.time || current.day_spec ) {
				addRevert();
			}

			row.appendChild( acts );
			row.appendChild( warn );
			showWarning();
			return row;
		}

		/** Distinct printed section headings in a block, in order. */
		function sectionsOf( block ) {
			var seen = [];
			( block.entries || [] ).forEach( function ( e ) {
				if ( e.section && -1 === seen.indexOf( e.section ) ) { seen.push( e.section ); }
			} );
			return seen;
		}

		/**
		 * Inline "add a line" editor. Returns {button, form} rather than one node
		 * so the button can live in the block's heading — the whole point of the
		 * panel is that adding a line is obvious without scrolling past 20 rows.
		 */
		function addLineForm( block ) {
			var open = el( 'button', 'tg-mini tg-add-btn', cfg.i18n.addLine );
			open.type = 'button';
			var form = el( 'div', 'tg-add-form' );
			form.hidden = true;

			var rowA = el( 'div', 'tg-row' );
			var labelIn = el( 'input' );
			labelIn.type = 'text';
			labelIn.placeholder = cfg.i18n.labelPlaceholder;
			labelIn.setAttribute( 'aria-label', cfg.i18n.labelPlaceholder );
			var timeIn = el( 'input' );
			timeIn.type = 'time';
			timeIn.setAttribute( 'aria-label', cfg.i18n.time );
			var noTimeWrap = el( 'label', 'tg-check' );
			var noTime = el( 'input' );
			noTime.type = 'checkbox';
			noTimeWrap.appendChild( noTime );
			noTimeWrap.appendChild( document.createTextNode( cfg.i18n.noTime ) );
			noTime.addEventListener( 'change', function () { timeIn.hidden = noTime.checked; } );
			rowA.appendChild( labelIn );
			rowA.appendChild( timeIn );
			rowA.appendChild( noTimeWrap );

			var rowB = el( 'div', 'tg-row' );
			var sectionSel = el( 'select' );
			sectionSel.setAttribute( 'aria-label', cfg.i18n.section );
			sectionsOf( block ).forEach( function ( s ) {
				var o = el( 'option', '', s );
				o.value = s;
				sectionSel.appendChild( o );
			} );
			var newOpt = el( 'option', '', cfg.i18n.newSection );
			newOpt.value = '__new__';
			sectionSel.appendChild( newOpt );
			var newSection = el( 'input' );
			newSection.type = 'text';
			newSection.placeholder = cfg.i18n.newSectionPlaceholder;
			newSection.setAttribute( 'aria-label', cfg.i18n.newSectionPlaceholder );
			newSection.hidden = true;
			sectionSel.addEventListener( 'change', function () {
				newSection.hidden = ( '__new__' !== sectionSel.value );
			} );
			rowB.appendChild( sectionSel );
			rowB.appendChild( newSection );

			var rowC = el( 'div', 'tg-row' );
			// Position: appended to the section, or straight after an existing line
			// (which merges it into that printed davening group).
			var posSel = el( 'select' );
			posSel.setAttribute( 'aria-label', cfg.i18n.position );
			var endOpt = el( 'option', '', cfg.i18n.atSectionEnd );
			endOpt.value = '';
			posSel.appendChild( endOpt );
			( block.entries || [] ).forEach( function ( e ) {
				if ( ! e.rule_id ) { return; }
				var o = el( 'option', '', cfg.i18n.after + ' ' + ( e.label || e.rule_id ) + ( e.time ? ( ' ' + e.time ) : '' ) );
				o.value = e.rule_id;
				posSel.appendChild( o );
			} );
			rowC.appendChild( posSel );

			var isWeek = ( 'day' !== block.type );
			var daysIn = null;
			if ( isWeek ) {
				daysIn = el( 'input' );
				daysIn.type = 'text';
				daysIn.placeholder = cfg.i18n.daysPlaceholder;
				daysIn.setAttribute( 'aria-label', cfg.i18n.daysPlaceholder );
				rowC.appendChild( daysIn );
			}

			var rowD = el( 'div', 'tg-row tg-row-end' );
			var cancel = el( 'button', 'tg-mini', cfg.i18n.cancel );
			cancel.type = 'button';
			var save = el( 'button', 'tg-mini', cfg.i18n.add );
			save.type = 'button';
			rowD.appendChild( cancel );
			rowD.appendChild( save );

			function reset() {
				labelIn.value = '';
				timeIn.value = '';
				newSection.value = '';
				if ( daysIn ) { daysIn.value = ''; }
				sectionSel.selectedIndex = 0;
				posSel.selectedIndex = 0;
				noTime.checked = false;
				timeIn.hidden = false;
				newSection.hidden = true;
				form.hidden = true;
				open.hidden = false;
			}

			open.addEventListener( 'click', function () {
				open.hidden = true;
				form.hidden = false;
				labelIn.focus();
			} );
			cancel.addEventListener( 'click', reset );
			save.addEventListener( 'click', function () {
				var label = labelIn.value.trim();
				if ( ! label ) { labelIn.focus(); return; }
				if ( ! noTime.checked && ! timeIn.value ) { timeIn.focus(); return; }
				var section = ( '__new__' === sectionSel.value ) ? newSection.value.trim() : sectionSel.value;
				var id = 'add:' + Date.now().toString( 36 );
				var line = {
					rule_id: id,
					section: section || null,
					label: label,
					kind: noTime.checked ? 'freetext' : 'minyan',
					day_spec: ( daysIn && daysIn.value.trim() ) ? daysIn.value.trim() : null,
					date: block.date || null,
					time: noTime.checked ? '' : timeIn.value,
					qualifier: null,
					source: 'manual'
				};
				if ( posSel.value ) { line.after = posSel.value; }
				state.overrides.lines[ blockKey( block ) + '|' + id ] = line;
				edited();
				reset();
				refresh();
			} );

			form.appendChild( rowA );
			form.appendChild( rowB );
			form.appendChild( rowC );
			form.appendChild( rowD );
			return { button: open, form: form };
		}

		/**
		 * Lines this visitor hid. They are absent from the engine's output, so the
		 * editor lists them separately with a way to bring them back.
		 */
		function hiddenLinesGroup( block, shown ) {
			var prefix = blockKey( block ) + '|';
			var calc = {};
			( state.calculated[ blockKey( block ) ] || [] ).forEach( function ( e ) { calc[ e.rule_id ] = e; } );
			var keys = blockLines( blockKey( block ) ).filter( function ( key ) {
				return state.overrides.lines[ key ].suppress && -1 === shown.indexOf( key.slice( prefix.length ) );
			} );
			if ( ! keys.length ) { return null; }

			var wrap = el( 'div', 'tg-hidden' );
			wrap.appendChild( el( 'div', 'tg-section', cfg.i18n.hiddenLines ) );
			keys.forEach( function ( key ) {
				var was = state.hiddenLines[ key ] || calc[ key.slice( prefix.length ) ] || {};
				var row = el( 'div', 'tg-line is-off' );
				var label = el( 'div', 'tg-line-label' );
				label.appendChild( document.createTextNode( was.label || key.slice( prefix.length ) ) );
				if ( was.day_spec ) { label.appendChild( el( 'span', 'tg-line-days', ' ' + was.day_spec ) ); }
				if ( was.time ) { label.appendChild( el( 'span', 'tg-line-days', ' · ' + was.time ) ); }
				row.appendChild( label );
				var acts = el( 'div', 'tg-line-acts' );
				var restore = el( 'button', 'tg-mini', cfg.i18n.restoreLine );
				restore.type = 'button';
				restore.addEventListener( 'click', function () {
					delete state.overrides.lines[ key ];
					delete state.hiddenLines[ key ];
					edited();
					refresh();
				} );
				acts.appendChild( restore );
				row.appendChild( acts );
				wrap.appendChild( row );
			} );
			return wrap;
		}

		function notesEditor( block ) {
			var key = blockKey( block );
			var wrap = el( 'div', 'tg-notes' );
			wrap.appendChild( el( 'div', 'tg-section', cfg.i18n.notes ) );

			var edit = state.overrides.notes[ key ] || { removed: [], added: [] };
			var originals = state.originalNotes[ key ] || ( block.notes || [] );

			function entry() {
				var e = state.overrides.notes[ key ] || { removed: [], added: [] };
				e.removed = e.removed || [];
				e.added = e.added || [];
				state.overrides.notes[ key ] = e;
				return e;
			}

			originals.forEach( function ( text, idx ) {
				var line = el( 'div', 'tg-note' );
				var label = el( 'label' );
				var cb = el( 'input' );
				cb.type = 'checkbox';
				cb.checked = ( -1 === ( edit.removed || [] ).indexOf( idx ) );
				cb.addEventListener( 'change', function () {
					var e = entry();
					var at = e.removed.indexOf( idx );
					if ( cb.checked && at > -1 ) { e.removed.splice( at, 1 ); }
					if ( ! cb.checked && -1 === at ) { e.removed.push( idx ); }
					edited();
					scheduleRefresh();
				} );
				label.appendChild( cb );
				label.appendChild( el( 'span', '', text ) );
				line.appendChild( label );
				wrap.appendChild( line );
			} );

			( edit.added || [] ).forEach( function ( text, i ) {
				var line = el( 'div', 'tg-note' );
				var ta = el( 'textarea' );
				ta.rows = 2;
				ta.value = text;
				ta.setAttribute( 'aria-label', cfg.i18n.noteText );
				ta.addEventListener( 'input', function () {
					entry().added[ i ] = ta.value;
					edited();
					scheduleRefresh();
				} );
				var del = el( 'button', 'tg-mini is-danger', '×' );
				del.type = 'button';
				del.title = cfg.i18n.removeNote;
				del.setAttribute( 'aria-label', cfg.i18n.removeNote );
				del.addEventListener( 'click', function () {
					entry().added.splice( i, 1 );
					edited();
					refresh();
				} );
				line.appendChild( ta );
				line.appendChild( del );
				wrap.appendChild( line );
			} );

			var add = el( 'button', 'tg-mini', cfg.i18n.addNote );
			add.type = 'button';
			add.addEventListener( 'click', function () {
				entry().added.push( '' );
				buildEditor();   // an empty note prints nothing: no need to ask the server
			} );
			wrap.appendChild( add );
			return wrap;
		}

		/**
		 * School holidays, per week: which of Mon.–Fri. get the 9:15am
		 * Shacharis. Term dates cannot be calculated, so this is set by hand —
		 * carried in the line overrides under the reserved id
		 * "week:<sunday>|school_holidays". The engine echoes what it applied as
		 * block.school_holidays, which is how a setting saved by the shul shows
		 * up ticked here; once touched, the visitor's own list (even an empty
		 * one) is sent, so unticking a saved day really removes it.
		 */
		var SCHOOL_DAYS = [ 'Mon.', 'Tues.', 'Wed.', 'Thurs.', 'Fri.' ];

		/** Every Mon.–Fri. the block covers (a sheet may start mid-week). */
		function isHoliday( block, days ) {
			return SCHOOL_DAYS.every( function ( d, i ) {
				return days.indexOf( d ) !== -1 || addDays( block.civil_start, i + 1 ) < ( block.first_day || '' );
			} );
		}

		/** Set a week's school-holiday days; back to how it started is no edit. */
		function setSchool( block, days ) {
			var key = blockKey( block );
			if ( state.schoolBase[ key ] && stable( state.schoolBase[ key ] ) === stable( days ) ) {
				delete state.overrides.lines[ key + '|school_holidays' ];
			} else {
				state.overrides.lines[ key + '|school_holidays' ] = { days: days };
			}
		}

		// The one-tap switch above the sheet: the same setting, for every week on it.
		function weekBlocks() {
			return ( ( state.doc && state.doc.blocks ) || [] ).filter( function ( b ) { return 'week' === b.type; } );
		}

		function syncSchedule() {
			var blocks = weekBlocks();
			var all = blocks.length && blocks.every( function ( b ) { return isHoliday( b, b.school_holidays || [] ); } );
			var none = blocks.length && blocks.every( function ( b ) { return ! ( b.school_holidays || [] ).length; } );
			var now = none ? 'regular' : ( all ? 'holiday' : '' );
			qa( '[data-schedule]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( b.dataset.schedule === now ) );
			} );
			ui.scheduleHint.textContent = ! blocks.length ? '' : 'regular' === now ? cfg.i18n.scheduleRegular
				: 'holiday' === now ? cfg.i18n.scheduleHoliday : cfg.i18n.scheduleMixed;
		}

		function setSchedule( which ) {
			weekBlocks().forEach( function ( b ) {
				setSchool( b, 'holiday' === which ? SCHOOL_DAYS.slice() : [] );
			} );
			edited();
			refresh();
		}

		function schoolHolidays( block ) {
			var key = blockKey( block ) + '|school_holidays';
			var mine = state.overrides.lines[ key ];
			var current = ( mine && mine.days ) || block.school_holidays || [];
			var wrap = el( 'div', 'tg-school' );
			wrap.appendChild( el( 'span', 'tg-school-title', cfg.i18n.schoolHolidays ) );

			var boxes = [];
			function commit() {
				setSchool( block, SCHOOL_DAYS.filter( function ( d, i ) { return boxes[ i ].checked; } ) );
				edited();
				refresh();
			}
			var days = el( 'span', 'tg-school-days' );
			SCHOOL_DAYS.forEach( function ( day ) {
				var lab = el( 'label', 'tg-school-day' );
				var cb = el( 'input' );
				cb.type = 'checkbox';
				cb.checked = current.indexOf( day ) !== -1;
				cb.addEventListener( 'change', commit );
				boxes.push( cb );
				lab.appendChild( cb );
				lab.appendChild( el( 'span', '', day ) );
				days.appendChild( lab );
			} );
			wrap.appendChild( days );

			var whole = isHoliday( block, current );
			var all = el( 'button', 'tg-mini', whole ? cfg.i18n.schoolNone : cfg.i18n.schoolAll );
			all.type = 'button';
			all.addEventListener( 'click', function () {
				boxes.forEach( function ( cb ) { cb.checked = ! whole; } );
				commit();
			} );
			wrap.appendChild( all );
			wrap.appendChild( el( 'span', 'tg-school-hint', cfg.i18n.schoolHint ) );
			return wrap;
		}

		/**
		 * One tefilla of the week, by day: each row is the days that share the same
		 * times. Changing a time changes it for that row's days; tapping a day gives
		 * it a row of its own. What that means in sheet lines is day-times.js's job.
		 */
		function dayGroup( block, group ) {
			var bkey = blockKey( block );
			var apartKey = bkey + '|' + group.label;
			var idPrefix = 'add:day-' + group.label.replace( /[^A-Za-z0-9]/g, '' ).slice( 0, 30 ) + '-';
			var all = [];
			group.calc.concat( group.now ).forEach( function ( e ) { all = all.concat( D.expand( e.day_spec ) ); } );
			var calcTable = D.byDay( group.calc, all );
			var table = D.byDay( group.now, all );

			var wrap = el( 'div', 'tg-days' );
			var head = el( 'div', 'tg-days-head' );
			head.appendChild( el( 'span', 'tg-days-label', group.label ) );
			var tag = el( 'span', 'tg-tag is-override', cfg.i18n.tagAdjusted );
			var revert = el( 'button', 'tg-mini', cfg.i18n.revert );
			revert.type = 'button';
			revert.title = cfg.i18n.revertHint;
			revert.addEventListener( 'click', function () {
				clear();
				delete state.apart[ apartKey ];
				edited();
				refresh();
			} );
			head.appendChild( tag );
			head.appendChild( revert );
			wrap.appendChild( head );
			var list = el( 'div' );
			wrap.appendChild( list );
			var warn = el( 'div', 'tg-warn' );
			wrap.appendChild( warn );

			/** Drop every edit this group owns. */
			function clear() {
				group.calc.concat( group.now ).forEach( function ( e ) {
					delete state.overrides.lines[ bkey + '|' + e.rule_id ];
				} );
				blockLines( bkey ).forEach( function ( k ) {
					if ( 0 === k.indexOf( bkey + '|' + idPrefix ) ) { delete state.overrides.lines[ k ]; }
				} );
			}

			function sync() {
				var changed = stable( table ) !== stable( calcTable );
				tag.hidden = revert.hidden = ! changed;
				var msgs = [];
				Object.keys( table ).forEach( function ( d ) {
					table[ d ].forEach( function ( t ) {
						if ( -1 !== calcTable[ d ].indexOf( t ) ) { return; }   // the engine's own
						group.calc.forEach( function ( e ) {
							if ( -1 === D.expand( e.day_spec ).indexOf( d ) ) { return; }
							var m = boundWarning( t, e.bound );
							if ( m && -1 === msgs.indexOf( m ) ) { msgs.push( m ); }
						} );
					} );
				} );
				warn.textContent = msgs.length ? '⚠ ' + msgs.join( ' ' ) : '';
			}

			function commit( now ) {
				clear();
				var edits = D.plan( group.calc, table, idPrefix );
				Object.keys( edits ).forEach( function ( rid ) {
					state.overrides.lines[ bkey + '|' + rid ] = edits[ rid ];
				} );
				sync();
				edited();
				if ( now ) { refresh(); } else { scheduleRefresh(); }
			}

			function timeInput( value, row, label ) {
				var cell = el( 'span', 'tg-days-time' );
				var input = el( 'input' );
				input.type = 'time';
				input.value = value;
				input.setAttribute( 'aria-label', group.label + ' ' + label + ' — ' + cfg.i18n.time );
				input.addEventListener( 'input', function () {
					if ( input.value ) { take( false ); }
				} );
				var del = el( 'button', 'tg-x', '×' );
				del.type = 'button';
				del.title = cfg.i18n.removeTime;
				del.setAttribute( 'aria-label', cfg.i18n.removeTime + ' ' + value );
				del.addEventListener( 'click', function () {
					cell.parentNode.removeChild( cell );
					take( true );
					draw();
				} );
				cell.appendChild( input );
				cell.appendChild( del );

				/** Read the row's boxes back into its days. */
				function take( now ) {
					var times = [];
					Array.prototype.forEach.call( row.node.querySelectorAll( 'input' ), function ( i ) {
						if ( i.value && -1 === times.indexOf( i.value ) ) { times.push( i.value ); }
					} );
					times.sort();
					row.days.forEach( function ( d ) { table[ d ] = times.slice(); } );
					commit( now );
				}
				return cell;
			}

			function draw( focusDay ) {
				list.innerHTML = '';
				var apart = state.apart[ apartKey ] || [];
				D.rows( table, apart ).forEach( function ( row ) {
					var node = row.node = el( 'div', 'tg-days-row' );
					var name = D.collapse( row.days );
					var chips = el( 'span', 'tg-chips' );
					row.days.forEach( function ( d ) {
						var alone = 1 === row.days.length;
						var chip = el( 'button', 'tg-chip', d );
						chip.type = 'button';
						// On its own already: tapping puts it back with the rest.
						var back = alone && ( row.apart || stable( table[ d ] ) !== stable( calcTable[ d ] ) );
						chip.title = ( alone ? cfg.i18n.joinDay : cfg.i18n.splitDay ).replace( '%s', d );
						chip.setAttribute( 'aria-label', chip.title );
						chip.disabled = alone && ! back;
						chip.addEventListener( 'click', function () {
							if ( ! alone ) {
								state.apart[ apartKey ] = apart.concat( d );
								draw( d );
								return;
							}
							state.apart[ apartKey ] = apart.filter( function ( x ) { return x !== d; } );
							var same = stable( table[ d ] ) === stable( calcTable[ d ] );
							table[ d ] = calcTable[ d ].slice();
							draw();
							if ( ! same ) { commit( true ); }
						} );
						chips.appendChild( chip );
					} );
					node.appendChild( chips );
					var times = el( 'span', 'tg-times' );
					row.times.forEach( function ( t ) { times.appendChild( timeInput( t, row, name ) ); } );
					if ( ! row.times.length ) { times.appendChild( el( 'span', 'tg-days-none', cfg.i18n.noMinyan ) ); }
					var add = el( 'button', 'tg-mini tg-add-time', cfg.i18n.addTime );
					add.type = 'button';
					add.setAttribute( 'aria-label', cfg.i18n.addTime + ' ' + group.label + ' ' + name );
					add.addEventListener( 'click', function () {
						var cell = timeInput( '', row, name );
						times.insertBefore( cell, add );
						cell.firstChild.focus();
					} );
					times.appendChild( add );
					node.appendChild( times );
					list.appendChild( node );
					if ( focusDay && 1 === row.days.length && row.days[0] === focusDay ) {
						var first = node.querySelector( 'input' ) || add;
						first.focus();
					}
				} );
			}

			draw();
			sync();
			return wrap;
		}

		/** The week's tefillos that can be shown by day: label -> {calc, now}. */
		function dayGroups( block ) {
			var calc = state.calculated[ blockKey( block ) ];
			var groups = {};
			if ( ! D || 'week' !== block.type || ! calc ) { return groups; }
			calc.filter( D.isDayLine ).forEach( function ( e ) {
				var g = groups[ e.label ] = groups[ e.label ] || { label: e.label, section: e.section, calc: [], now: [] };
				g.calc.push( e );
			} );
			Object.keys( groups ).forEach( function ( label ) {
				var g = groups[ label ], seen = {};
				g.now = ( block.entries || [] ).filter( function ( e ) {
					return e.label === label && e.section === g.section && D.isDayLine( e );
				} );
				// Edits are keyed by rule id, so two lines sharing one cannot be told
				// apart; leave such a tefilla as plain rows.
				var clash = g.calc.some( function ( e ) {
					var dup = seen[ e.rule_id ] || e.section !== g.section;
					seen[ e.rule_id ] = true;
					return dup;
				} );
				if ( clash ) { delete groups[ label ]; }
			} );
			return groups;
		}

		function buildBlock( block ) {
			var wrap = el( 'div', 'tg-block' );
			var add = addLineForm( block );
			var bkey = blockKey( block );

			// The add-line button lives in the heading (and its form right
			// under it) so adding a time is the first thing visible for a
			// block, not something found by scrolling past every line.
			var head = el( 'div', 'tg-block-head' );
			head.appendChild( el( 'h4', 'tg-block-title',
				block.title || ( block.weekday ? ( block.weekday + ' ' + ( block.hebrew_date || '' ) ) : '' ) ) );
			head.appendChild( add.button );
			wrap.appendChild( head );
			wrap.appendChild( add.form );
			if ( 'week' === block.type ) {
				var held = state.saved[ block.civil_start ] && state.saved[ block.civil_start ].rec;
				if ( held && held.versions.length ) {
					wrap.appendChild( versionPicker( block.civil_start, held ) );
				}
				wrap.appendChild( schoolHolidays( block ) );
			}

			var groups = dayGroups( block ), shown = [], drawn = {};
			Object.keys( groups ).forEach( function ( label ) {
				groups[ label ].calc.concat( groups[ label ].now ).forEach( function ( e ) { shown.push( e.rule_id ); } );
			} );
			// A tefilla with every line removed is no longer in the sheet; list it in
			// its section all the same, so a time can be put back.
			var entries = ( block.entries || [] ).slice();
			Object.keys( groups ).forEach( function ( label ) {
				var g = groups[ label ];
				if ( g.now.length ) { return; }
				var at = entries.length;
				entries.some( function ( e, i ) { if ( e.section === g.section ) { at = i; return true; } return false; } );
				entries.splice( at, 0, g.calc[0] );
			} );

			var section = null;   // sentinel: no printed section seen yet
			var hinted = false;
			entries.forEach( function ( entry ) {
				var sec = entry.section || '';
				if ( sec !== section ) {
					section = sec;
					if ( sec ) { wrap.appendChild( el( 'div', 'tg-section', sec ) ); }
				}
				if ( -1 === shown.indexOf( entry.rule_id ) ) {
					wrap.appendChild( lineRow( entry, bkey ) );
				} else if ( ! drawn[ entry.label ] ) {
					drawn[ entry.label ] = true;
					if ( ! hinted ) {
						hinted = true;
						wrap.appendChild( el( 'div', 'tg-days-hint', cfg.i18n.daysHint ) );
					}
					wrap.appendChild( dayGroup( block, groups[ entry.label ] ) );
				}
			} );

			var hidden = hiddenLinesGroup( block, shown );
			if ( hidden ) { wrap.appendChild( hidden ); }
			wrap.appendChild( notesEditor( block ) );
			return wrap;
		}

		/** Is somebody mid-way through typing in this block? */
		function inUse( node ) {
			var a = document.activeElement;
			if ( node.querySelector( '.tg-add-form:not([hidden])' ) ) { return true; }
			return !! a && node.contains( a ) && ( 'TEXTAREA' === a.tagName ||
				( 'INPUT' === a.tagName && 'checkbox' !== a.type ) );
		}

		/**
		 * Bring the editor up to date, block by block: one whose lines and edits are
		 * unchanged is left alone, and one being typed in waits until it is not.
		 */
		var built = {}, waiting = false;
		function buildEditor() {
			var body = ui.editorBody;
			var blocks = ( state.doc && state.doc.blocks ) || [];
			var next = {};
			waiting = false;
			if ( ! blocks.length ) {
				body.innerHTML = '';
				built = {};
				body.appendChild( el( 'p', 'tg-empty', cfg.i18n.nothingToEdit ) );
				return;
			}
			var at = body.firstChild;
			blocks.forEach( function ( block ) {
				var key = blockKey( block ), old = built[ key ];
				var held = state.saved[ block.civil_start ] && state.saved[ block.civil_start ].rec;
				var sig = stable( [ block, onlyBlock( state.overrides.lines, key + '|' ),
					state.overrides.notes[ key ], state.originalNotes[ key ], held && held.rev ] );
				if ( old && old.sig !== sig && inUse( old.node ) ) {
					waiting = true;
				} else if ( ! old || old.sig !== sig ) {
					var node = buildBlock( block );
					if ( old && old.node.parentNode === body ) {
						if ( at === old.node ) { at = node; }
						body.replaceChild( node, old.node );
					}
					old = { sig: sig, node: node };
				}
				next[ key ] = old;
				if ( old.node === at ) { at = at.nextSibling; }
				else { body.insertBefore( old.node, at ); }
			} );
			while ( at ) { var gone = at; at = at.nextSibling; body.removeChild( gone ); }
			built = next;
		}

		function onlyBlock( map, prefix ) {
			var out = {};
			Object.keys( map ).forEach( function ( k ) { if ( 0 === k.indexOf( prefix ) ) { out[ k ] = map[ k ]; } } );
			return out;
		}

		// Once the typing stops, show what it led to (rows that now match merge).
		ui.editorBody.addEventListener( 'focusout', function () {
			setTimeout( function () { if ( waiting && ! state.busy ) { buildEditor(); } }, 0 );
		} );

		function setEditing( on ) {
			state.editing = !! on;
			root.classList.toggle( 'is-editing', state.editing );
			ui.editor.hidden = ! state.editing;
			if ( state.editing ) {
				state.viewBefore = state.view;
				buildEditor();
				if ( 'sheet' !== state.view ) { setView( 'sheet' ); }
			} else if ( state.viewBefore && state.viewBefore !== state.view ) {
				setView( state.viewBefore );   // the picture is rendered once, now
			}
			syncControls();
			fit();
		}

		// --- exports --------------------------------------------------------

		/**
		 * Downloads POST to admin-ajax through a throwaway form: the response is a
		 * file (Content-Disposition), and a POST body keeps long override sets off
		 * the query string.
		 */
		function download( kind, variant ) {
			var form = document.createElement( 'form' );
			form.method = 'POST';
			form.action = cfg.ajaxUrl;
			// _blank so a failure (which arrives as an HTML error page) is visible;
			// a successful download closes the tab on its own.
			form.target = '_blank';
			form.style.display = 'none';
			var fields = exportFields( kind, variant, false );
			Object.keys( fields ).forEach( function ( name ) {
				var input = document.createElement( 'input' );
				input.type = 'hidden';
				input.name = name;
				input.value = fields[ name ];
				form.appendChild( input );
			} );
			document.body.appendChild( form );
			form.submit();
			document.body.removeChild( form );
			say( cfg.i18n.preparing );
			setTimeout( function () { say( '' ); }, 4000 );
		}

		// --- WhatsApp -------------------------------------------------------

		function showWhatsApp() {
			ui.wa.hidden = false;
			ui.waStatus.textContent = '';
			ui.waText.value = '';
			ui.waOpen.hidden = true;
			setBusy( true, cfg.i18n.buildingText );
			api( '/whatsapp', payload( true ) ).then( function ( data ) {
				setBusy( false );
				ui.waText.value = data.text || '';
				if ( ui.waText.value ) {
					ui.waOpen.hidden = false;
					ui.waOpen.href = 'https://wa.me/?text=' + encodeURIComponent( ui.waText.value );
				}
				ui.waText.scrollTop = 0;   // show the top of the message, don't grab focus
				ui.wa.scrollIntoView( { block: 'nearest', behavior: 'smooth' } );
			} ).catch( function ( e ) {
				setBusy( false );
				ui.waStatus.textContent = ( 429 === e.status ? cfg.i18n.throttled : cfg.i18n.textFailed ) + ' ' + e.message;
			} );
		}

		function copyWhatsApp() {
			var text = ui.waText.value;
			if ( ! text ) { return; }
			var done = function () {
				ui.waStatus.textContent = cfg.i18n.copied;
				setTimeout( function () { ui.waStatus.textContent = ''; }, 2500 );
			};
			var fallback = function () {
				ui.waText.select();
				try { document.execCommand( 'copy' ); } catch ( e ) { /* nothing else to try */ }
				done();
			};
			if ( navigator.clipboard && navigator.clipboard.writeText ) {
				navigator.clipboard.writeText( text ).then( done, fallback );
			} else {
				fallback();
			}
		}

		// --- wiring ---------------------------------------------------------

		function moveWeek( delta ) {
			state.start = addDays( state.start, delta * 7 );
			syncControls();
			refresh();
		}

		ui.start.addEventListener( 'change', function () {
			var picked = dayOf( ui.start.value );
			if ( ! picked ) { ui.start.value = state.start; return; }
			state.start = picked;
			syncControls();
			refresh();
		} );

		qa( '[data-nav]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { moveWeek( parseInt( b.dataset.nav, 10 ) ); } );
		} );

		q( '[data-role="today"]' ).addEventListener( 'click', function () {
			state.start = currentSunday();
			syncControls();
			refresh();
		} );

		qa( '[data-weeks]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				state.weeks = parseInt( b.dataset.weeks, 10 ) || 1;
				syncControls();
				refresh();
			} );
		} );

		qa( '[data-style]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				if ( b.dataset.style === state.template ) { return; }
				state.template = b.dataset.style;
				syncControls();
				refresh();
			} );
		} );

		qa( '[data-layout]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				if ( b.dataset.layout === state.layout ) { return; }
				state.layout = b.dataset.layout;
				syncControls();
				refresh();
			} );
		} );

		ui.editToggle.addEventListener( 'click', function () { setEditing( ! state.editing ); } );

		ui.reset.addEventListener( 'click', function () {
			if ( ! hasEdits() ) { return; }
			if ( ! window.confirm( cfg.i18n.confirmReset ) ) { return; }
			rangeWeeks().forEach( function ( week ) { setWeek( week, null ); } );
			edited();
			refresh();
		} );

		ui.save.addEventListener( 'click', save );
		ui.discard.addEventListener( 'click', discard );
		qa( '[data-schedule]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				if ( 'true' !== b.getAttribute( 'aria-pressed' ) ) { setSchedule( b.dataset.schedule ); }
			} );
		} );
		ui.savedToggle.addEventListener( 'click', function () {
			ui.savedList.hidden = ! ui.savedList.hidden;
			ui.savedToggle.setAttribute( 'aria-expanded', String( ! ui.savedList.hidden ) );
			if ( ! ui.savedList.hidden ) { loadSavedList(); }
		} );
		window.addEventListener( 'beforeunload', function ( e ) {
			if ( changeCount( changes() ) ) { e.preventDefault(); e.returnValue = ''; }
		} );

		qa( '[data-export]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { download( b.dataset.export, b.dataset.variant ); } );
		} );

		q( '[data-role="wa-show"]' ).addEventListener( 'click', showWhatsApp );
		q( '[data-role="wa-copy"]' ).addEventListener( 'click', copyWhatsApp );
		q( '[data-role="wa-close"]' ).addEventListener( 'click', function () { ui.wa.hidden = true; } );

		qa( '[data-view]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				if ( b.dataset.view === state.view ) { return; }
				state.zoom.mode = 'fit';       // a new shape starts fitted
				setView( b.dataset.view );
			} );
		} );

		qa( '[data-zoom]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				var step = b.dataset.zoom;
				if ( 'fit' === step ) {
					state.zoom.mode = 'fit';
				} else {
					state.zoom.mode = 'manual';
					state.zoom.scale = Math.max( 0.4, Math.min( 2, scale() + ( '+' === step ? 0.1 : -0.1 ) ) );
				}
				fit();
			} );
		} );

		var fitTimer = null;
		window.addEventListener( 'resize', function () {
			clearTimeout( fitTimer );
			fitTimer = setTimeout( fit, 150 );
		} );

		root.addEventListener( 'keydown', function ( e ) {
			if ( 'Escape' === e.key && ! ui.wa.hidden ) { ui.wa.hidden = true; }
		} );

		syncViewChrome();
		syncControls();
		refresh();
	}

	function start() {
		var tags = document.querySelectorAll( 'script.ttcc-gen-config' );
		Array.prototype.forEach.call( tags, function ( tag ) {
			if ( tag.dataset.ttccBooted ) { return; }
			tag.dataset.ttccBooted = '1';
			var cfg;
			try { cfg = JSON.parse( tag.textContent ); } catch ( e ) { return; }
			var root = document.getElementById( cfg.id );
			if ( root ) { boot( root, cfg ); }
		} );
	}

	if ( 'loading' === document.readyState ) {
		document.addEventListener( 'DOMContentLoaded', start );
	} else {
		start();
	}
} )();
