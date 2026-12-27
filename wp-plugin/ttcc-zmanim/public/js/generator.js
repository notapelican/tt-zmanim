/**
 * Front-end timesheet generator ([ttcc_generator]).
 *
 * Built around the job people come to do: open the week, see what is different
 * about it, send it. Changing a time and setting up the sheet are one tap away.
 *
 * Same contract as the admin editor: the engine (via the sheet service) owns
 * every time; this UI only records overrides keyed by rule_id (edit / suppress /
 * add) plus block-level note edits, and asks the service to re-render. It never
 * computes or re-rounds a time. Styling is not exposed at all: the server
 * applies the site's house design, and the only choice here is Classic vs Modern.
 *
 * Override keys are block-scoped ("week:<sunday>|<rule_id>"), so edits survive a
 * change of range: an edit only ever applies to its own week.
 *
 * Saving is per week and shared: whoever opens a week starts from its saved
 * edits. state.overrides is what is on screen, state.saved what the server holds,
 * and the difference between them (changes()) is all that a save sends.
 *
 * What makes it quick: the share pictures are drawn here from the sheet's HTML
 * (share-canvas.js) instead of being rendered by the service for every look; the
 * weeks either side are fetched before they are asked for; and a week already
 * seen shows at once, then is checked for newer saves in the background.
 *
 * One panel, several screens (data-screen): home, setup, send, text, change,
 * saved. In a wide container the panel sits beside the sheet, with set-up folded
 * into home; in a narrow one each screen takes the whole width.
 */
( function () {
	'use strict';

	var D = window.TTCCDayTimes;
	var C = window.TTCCShareCanvas;
	var FRESH_MS = 60000;          // how long a loaded week is trusted before asking again
	var HOLD_MS = 600000;          // how long it may still be shown while asking
	var KEEP = 16;                 // previews held for going back and forth
	var WEEK_CARDS = [ -7, 7, 14, 21 ];  // "Other weeks", in days from the week shown

	var PAGE_W = 794;              // A4 width at 96dpi; the sheet HTML is fixed-width.
	var PAGE_H = 1123;
	var FIT_MAX = 900, FIT_MIN_H = 420;
	var DEBOUNCE_MS = 350;
	var PAGE_GAP = 10;             // gap decorate() puts between stacked pages
	var WIDE = 860;                // container width at which panel and sheet sit side by side; keep in step with generator.css

	// The tall 3:4 image is what most sheets are sent as, so the preview opens on it.
	var DEFAULT_VIEW = 'portrait';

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

	/** "2026-08-02" -> "2 Aug", with the year when it is more than half a year away. */
	function prettyDate( iso ) {
		var d = new Date( iso + 'T00:00:00' );
		if ( isNaN( d.getTime() ) ) { return iso; }
		var opts = { day: 'numeric', month: 'short' };
		if ( Math.abs( d - Date.now() ) > 183 * 864e5 ) { opts.year = 'numeric'; }
		try { return d.toLocaleDateString( 'en-AU', opts ); } catch ( e ) { return iso; }
	}
	/** "20:30" -> [ "8:30", "pm" ], as the sheet prints it. */
	function clock( t ) {
		var h = parseInt( t, 10 );
		return [ ( h % 12 || 12 ) + t.slice( 2, 5 ), h < 12 ? 'am' : 'pm' ];
	}
	function clockText( t ) { return t ? clock( t ).join( '' ) : ''; }
	/** "8:00am & 9:15am"; the am/pm is said once when it is shared. */
	function clockList( times ) {
		return times.map( function ( t, i ) {
			var c = clock( t ), next = times[ i + 1 ];
			return c[0] + ( next && clock( next )[1] === c[1] ? '' : c[1] );
		} ).join( ' & ' );
	}
	function shift( t, mins ) {
		var m = ( parseInt( t, 10 ) * 60 + parseInt( t.slice( 3 ), 10 ) + mins + 1440 ) % 1440;
		return pad( Math.floor( m / 60 ) ) + ':' + pad( m % 60 );
	}
	function button( cls, text, click ) {
		var b = el( 'button', cls, text );
		b.type = 'button';
		if ( click ) { b.addEventListener( 'click', click ); }
		return b;
	}

	function boot( root, cfg ) {
		var t9n = cfg.i18n;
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
			saved: {},           // Sunday -> { rec: saved record or null, at: when loaded }
			saving: false,
			previews: {},        // sheet key -> { data, at }
			html: '',            // the sheet as the service sent it
			shown: '',           // the document now in the preview iframe (sheet + canvas)
			htmlReady: false,
			doc: null,
			busy: 0,
			screen: 'home',
			open: '',            // the one thing open on the change screen
			days: {},            // item key -> the days being changed there
			view: DEFAULT_VIEW,  // 'sheet' | 'square' | 'portrait'
			files: {},           // image key -> { blob, at } ready to share
			quiet: 0,            // no loading ahead until this time (the service asked for a rest)
			zoom: { mode: 'fit', scale: 1 }
		};

		var q = function ( sel ) { return root.querySelector( sel ); };
		var qa = function ( sel ) { return Array.prototype.slice.call( root.querySelectorAll( sel ) ); };
		var role = function ( name ) { return q( '[data-role="' + name + '"]' ); };
		var ui = {
			start: role( 'start' ), dates: role( 'dates' ), today: role( 'today' ),
			title: role( 'title' ), diff: role( 'diff' ),
			status: role( 'status' ), alert: role( 'alert' ),
			editorBody: role( 'editor-body' ), reset: role( 'reset' ),
			savebar: role( 'savebar' ), saveState: role( 'save-state' ), save: role( 'save' ), discard: role( 'discard' ),
			savedList: role( 'saved-list' ), schedule: role( 'schedule' ),
			frame: role( 'frame' ), preview: role( 'preview' ), zoomVal: role( 'zoom-val' ),
			card: q( '.tg-card' ), pane: q( '.tg-pane' ), paneIn: q( '.tg-pane-in' ), foot: q( '.tg-foot' ),
			engine: role( 'engine' ), weeksList: role( 'weeks-list' ),
			waText: role( 'wa-text' ), waMini: role( 'wa-mini' ), waStatus: role( 'wa-status' ), waOpen: role( 'wa-open' )
		};

		function isWide() { return root.clientWidth >= WIDE; }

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

		/** What a request is about: the sheet on screen, or another run of weeks. */
		function here() { return { start: state.start, weeks: state.weeks }; }

		/** The Sundays of the weeks on a sheet. */
		function rangeWeeks( at ) {
			at = at || here();
			var out = [], week = sundayOf( at.start ), i;
			for ( i = 0; i < at.weeks; i++ ) { out.push( addDays( week, i * 7 ) ); }
			return out;
		}

		/**
		 * What to send. `known` lists the weeks whose edits this page already holds;
		 * the server starts any other week from its saved edits and returns them.
		 * A week loaded a while ago with nothing unsaved is asked for again, so a
		 * colleague's save shows up — except for an export, which must be exactly
		 * what is on screen (`asShown`).
		 */
		function payload( asShown, at ) {
			at = at || here();
			var dirty = dirtyWeeks();
			var known = rangeWeeks( at ).filter( function ( week ) {
				var s = state.saved[ week ];
				return s && ( asShown || Date.now() - s.at < FRESH_MS || dirty[ week ] );
			} );
			return {
				start: at.start,
				weeks: at.weeks,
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
			var text = t9n.savedAt.replace( '%s', prettyDate( rec.at.slice( 0, 10 ) ) + ', ' + rec.at.slice( 11, 16 ) );
			return rec.by ? text + ' ' + t9n.savedBy.replace( '%s', rec.by ) : text;
		}

		function syncSave() {
			var n = changeCount( changes() );
			ui.savebar.hidden = ! n;
			ui.save.disabled = ui.discard.disabled = state.saving;
			ui.save.textContent = state.saving ? t9n.saving : t9n.saveChanges;
			ui.saveState.textContent = n ? t9n.unsaved : '';
			ui.reset.hidden = ! hasEdits();
			renderDiff();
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
				say( t9n.savedNow );
								// The sheet on screen is already the saved one, unless somebody
				// else's changes to the same week came back with it.
				if ( moved ) { refresh(); } else if ( 'change' === state.screen ) { buildEditor(); }
			} ).catch( function ( e ) {
				state.saving = false;
				syncSave();
				fail( ( 429 === e.status ? t9n.throttled : t9n.saveFailed ) + ' ' + e.message );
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
		}

		function discard() {
			if ( ! window.confirm( t9n.confirmDiscard ) ) { return; }
			Object.keys( dirtyWeeks() ).forEach( function ( week ) {
				setWeek( week, state.saved[ week ] && state.saved[ week ].rec );
			} );
			edited();
			refresh();
		}

		function versionPicker( week, rec ) {
			var sel = el( 'select', 'tg-versions' );
			sel.setAttribute( 'aria-label', t9n.versions );
			sel.appendChild( el( 'option', '', t9n.versions ) );
			rec.versions.forEach( function ( v ) {
				var o = el( 'option', '', savedLabel( v ) + ' · ' + t9n.changeCount.replace( '%d', v.count ) );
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
					say( t9n.versionLoaded );
				} ).catch( function ( e ) { fail( t9n.versionFailed + ' ' + e.message ); } );
			} );
			return sel;
		}

		function loadSavedList() {
			api( '/saved', {} ).then( function ( data ) {
				ui.savedList.textContent = '';
				if ( ! data.weeks.length ) {
					ui.savedList.appendChild( el( 'p', 'tg-saved-none', t9n.noSaved ) );
				}
				data.weeks.forEach( function ( w ) {
					var b = el( 'button', 'tg-saved-week' );
					b.type = 'button';
					b.appendChild( el( 'b', '', dateRange( w.week, addDays( w.week, 6 ) ) ) );
					b.appendChild( el( 'span', '', t9n.changeCount.replace( '%d', w.count ) + ' · ' + savedLabel( w ) ) );
					b.addEventListener( 'click', function () {
						state.start = w.week;
						state.weeks = 1;
						goWeek();
						setScreen( 'home' );
					} );
					ui.savedList.appendChild( b );
				} );
			} ).catch( function ( e ) { fail( e.message ); } );
		}

		// --- telling people things ------------------------------------------

		var busyTimer = null, sayTimer = null;
		/** Only mention work that takes long enough to notice. */
		function setBusy( on, message ) {
			state.busy = Math.max( 0, state.busy + ( on ? 1 : -1 ) );
			clearTimeout( busyTimer );
			if ( ! state.busy ) {
				root.classList.remove( 'is-busy' );
				if ( ui.status.classList.contains( 'is-working' ) ) { say( '' ); }
				return;
			}
			busyTimer = setTimeout( function () {
				root.classList.add( 'is-busy' );
				say( message || t9n.working, true );
			}, 250 );
		}

		function say( message, working ) {
			clearTimeout( sayTimer );
			ui.status.textContent = message || '';
			ui.status.classList.toggle( 'is-working', !! working );
			if ( message && ! working ) { sayTimer = setTimeout( function () { say( '' ); }, 4000 ); }
		}

		function fail( message ) {
			ui.alert.hidden = false;
			ui.alert.textContent = message;
		}
		function clearFail() {
			ui.alert.hidden = true;
			ui.alert.textContent = '';
		}
		function why( e, text ) { return ( 429 === e.status ? t9n.throttled : text ) + ' ' + e.message; }

		/** Does anything on this sheet differ from the calculated one? */
		function hasEdits() {
			var weeks = rangeWeeks();
			return Object.keys( onlyWeeks( state.overrides.lines, weeks ) ).length > 0 ||
				Object.keys( onlyWeeks( noteEdits(), weeks ) ).length > 0;
		}

		function edited() { syncSave(); }

		// --- screens ---------------------------------------------------------

		function show( screen ) {
			var was = state.screen;
			state.screen = screen;
			root.setAttribute( 'data-screen', screen );
			if ( 'change' === screen ) { buildEditor(); }
			if ( 'saved' === screen ) { loadSavedList(); }
			if ( 'send' === screen || 'text' === screen ) { loadText(); }
			if ( 'send' === screen ) { drawBands(); makeReady( 'portrait' ); }
			if ( 'home' === screen ) { state.open = ''; fitTitle(); }
			if ( was === screen ) { return; }
			fit();
			keepFocus( was );
			// Start each screen at its top; never pull the page down to meet it.
			if ( root.getBoundingClientRect().top < 0 ) { root.scrollIntoView( { block: 'start' } ); }
		}

		/** The button that was pressed has gone with its screen: move on to the new one, and back again after. */
		var opener = null;
		function keepFocus( was ) {
			var a = document.activeElement;
			if ( ! a || ! root.contains( a ) || a.offsetParent ) { return; }
			var to = opener;
			if ( 'home' !== state.screen ) {
				if ( 'home' === was ) { opener = a; }
				to = q( '.tg-' + state.screen + ' [data-go="home"]' );
			}
			if ( to && to.offsetParent ) { to.focus( { preventScroll: true } ); }
		}

		/** Move to a screen so that the phone's Back button comes home from it. */
		function setScreen( screen ) {
			if ( screen === state.screen ) { return; }
			var held = history.state && history.state.ttccGen;
			if ( 'home' === screen ) {
				if ( held ) { history.back(); } else { show( 'home' ); }
				return;
			}
			try { history[ held ? 'replaceState' : 'pushState' ]( { ttccGen: screen }, '' ); } catch ( e ) { /* sandboxed page */ }
			show( screen );
		}

		// --- range ----------------------------------------------------------

		// A range always ends on a Shabbos. The start may be any weekday, in
		// which case the first week is short: the engine clips it and prints
		// nothing for the days before (see RENDERER-CONTRACT first_day).
		function endDate() {
			var dow = new Date( state.start + 'T00:00:00' ).getDay();  // 0 Sun .. 6 Shabbos
			return addDays( state.start, ( 6 - dow ) + ( state.weeks - 1 ) * 7 );
		}

		/** "27 Dec to 2 Jan"; the month is said once when it is shared. */
		function dateRange( from, to ) {
			var a = prettyDate( from ), b = prettyDate( to );
			var pa = a.split( ' ' ), pb = b.split( ' ' );
			if ( pa.slice( 1 ).join() === pb.slice( 1 ).join() ) { a = pa[0]; }
			else if ( pa[2] && pa[2] === pb[2] ) { a = pa[0] + ' ' + pa[1]; }
			return a + ' ' + t9n.to + ' ' + b;
		}

		function docWeeks( doc ) {
			return ( ( doc && doc.blocks ) || [] ).filter( function ( b ) { return 'week' === b.type; } );
		}

		/** What to call a sheet: its parsha, or its first and last. */
		function docTitle( doc ) {
			var blocks = docWeeks( doc );
			if ( ! blocks.length ) { blocks = ( doc && doc.blocks ) || []; }
			if ( ! blocks.length ) { return ''; }
			var name = function ( b ) { return b.parsha || b.title || ''; };
			var first = name( blocks[0] ), last = name( blocks[ blocks.length - 1 ] );
			// A yom-tov fortnight can repeat one parsha: say it once.
			return first === last ? first : first + ' ' + t9n.to + ' ' + last;
		}

		/** The parsha as large as the panel allows, on two lines if it is long. */
		function fitTitle() {
			var h = ui.title, text = h.dataset.text || '', width = h.parentNode.clientWidth - 40;
			if ( ! text || width < 50 ) { return; }
			function widest( lines ) {
				h.textContent = '';
				return Math.max.apply( null, lines.map( function ( line ) {
					var s = h.appendChild( el( 'span', '', line ) );
					return s.getBoundingClientRect().width;
				} ) );
			}
			h.style.fontSize = '100px';
			var max = isWide() ? 124 : 96;
			var lines = [ text ], size = Math.min( max, 100 * width / widest( lines ) );
			var at = text.indexOf( ' ' + t9n.to + ' ' );
			var cut = at > 0 ? at + 1 : ( text.indexOf( '–' ) + 1 || text.indexOf( ' ' ) + 1 );
			if ( size < 64 && cut ) {
				lines = [ text.slice( 0, cut ).trim(), text.slice( cut ).trim() ];
				size = Math.min( max * 0.8, 100 * width / widest( lines ) );
			}
			h.style.fontSize = Math.floor( size ) + 'px';
		}

		/** The start of a long note; the sheet has the rest. */
		function brief( text ) {
			text = text.charAt( 0 ).toUpperCase() + text.slice( 1 );
			return text.length <= 90 ? text : text.slice( 0, 80 ).replace( /\s+\S*$/, '' ) + '…';
		}

		/** The "Different this week" lines for a block: when, and what. */
		function differences( block ) {
			var out = [];
			function add( key, text ) {
				var same = out.filter( function ( r ) { return r[1] === text; } )[0];
				if ( same && D.expand( same[0] ).length && D.expand( key ).length ) {
					same[0] = D.collapse( D.expand( same[0] ).concat( D.expand( key ) ) );
				} else { out.push( [ key, text ] ); }
			}
			if ( 'day' === block.type ) {
				add( block.weekday || '', block.title || '' );
				return out;
			}
			( block.notes || [] ).forEach( function ( n ) {
				var m;
				if ( 0 === n.indexOf( 'It is customary to not make Kiddush' ) ) { return; }   // every week
				if ( ( m = /^(\w+\.) \d+ \w+ is a (.+)$/.exec( n ) ) ) { add( m[1], m[2].charAt( 0 ).toUpperCase() + m[2].slice( 1 ) ); }
				else if ( ( m = /^(Rosh Chodesh): (.+)$/.exec( n ) ) ) { add( m[1], m[2].charAt( 0 ).toUpperCase() + m[2].slice( 1 ) ); }
				else { add( t9n.note, brief( n.replace( /^Note: /, '' ) ) ); }
			} );
			( block.entries || [] ).forEach( function ( e ) {
				if ( 'notice' === e.kind ) { add( t9n.note, brief( e.label ) ); }
				if ( 'fast' === e.kind && 'Fast start' === e.label ) { add( e.day_spec || t9n.note, e.section ); }
			} );
			if ( ( block.school_holidays || [] ).length ) { add( D.collapse( block.school_holidays ), t9n.schoolDiff ); }
			var shabbos = ( block.shabbos_yom_tov || [] ).concat( block.shabbos_labels || [] );
			if ( shabbos.length ) { add( t9n.shabbos, shabbos.join( ', ' ) ); }
			return out;
		}

		function renderDiff() {
			var doc = state.doc;
			if ( ! doc ) { return; }
			var MAX = 7, rows = [], many = docWeeks( doc ).length > 1;
			( doc.blocks || [] ).forEach( function ( b ) {
				differences( b ).forEach( function ( r ) {
					// Shabbos Yom Tov is named by its own day block as well.
					if ( rows.some( function ( x ) { return x.join() === r.join(); } ) && ! many ) { return; }
					rows.push( r );
				} );
			} );
			// "Fast of Taanis Bechorim" beside "Erev Pesach, Taanis Bechorim" says it twice.
			rows = rows.filter( function ( r ) {
				var fast = /^Fast of (.+)$/.exec( r[1] );
				return ! fast || ! rows.some( function ( x ) { return x !== r && -1 !== x[1].indexOf( fast[1] ); } );
			} );
			var more = rows.length - MAX;
			if ( more > 0 ) { rows = rows.slice( 0, MAX ).concat( [ [ '', t9n.moreDiff.replace( '%d', more ) ] ] ); }

			var last = null;
			rangeWeeks().forEach( function ( week ) {
				var rec = state.saved[ week ] && state.saved[ week ].rec;
				if ( ! rec || ! ( Object.keys( rec.lines ).length + Object.keys( rec.notes ).length ) ) { return; }
				if ( ! last || rec.at > last.at ) { last = rec; }
			} );
			if ( changeCount( changes() ) ) { rows.push( [ t9n.byHand, t9n.unsaved ] ); }
			else if ( last ) { rows.push( [ t9n.byHand, t9n.changedSaved.replace( '%s', savedLabel( last ) ) ] ); }
			if ( ! rows.length ) { rows.push( [ '', t9n.regularWeek ] ); }

			ui.diff.textContent = '';
			rows.forEach( function ( r ) {
				if ( r[0] ) { ui.diff.appendChild( el( 'dt', '', r[0] ) ); }
				ui.diff.appendChild( el( 'dd', r[0] ? '' : 'is-alone', r[1] ) );
			} );
		}

		function syncControls() {
			ui.start.value = state.start;
			ui.dates.textContent = dateRange( state.start, endDate() );
			ui.today.hidden = sundayOf( state.start ) === sundayOf( cfg.sunday );
			qa( '[data-set]' ).forEach( function ( s ) { s.value = String( state[ s.dataset.set ] ); } );
			syncSchedule();
			syncSave();
		}

		function renderHome() {
			var title = docTitle( state.doc );
			if ( title !== ui.title.dataset.text ) {
				ui.title.dataset.text = title;
				fitTitle();
			}
			qa( '[data-name]' ).forEach( function ( n ) { n.textContent = n.dataset.name.replace( '%s', title ); } );
			var pages = state.html.split( 'class="page ' ).length - 1;
			qa( '[data-role="pages-note"]' ).forEach( function ( note ) {
				note.hidden = pages < 2;
				note.textContent = pages < 2 ? '' : t9n.squarePartial.replace( '%d', pages );
			} );
		}

		// --- preview --------------------------------------------------------

		function frameDoc() {
			try { return ui.preview.contentDocument; } catch ( e ) { return null; }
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

		/** Dress the document for looking at (and tapping); none of this is sent. */
		function decorate() {
			var doc = frameDoc();
			if ( ! doc || ! doc.head ) { return; }
			var st = doc.getElementById( 'ttcc-gen-style' );
			if ( ! st ) {
				st = doc.createElement( 'style' );
				st.id = 'ttcc-gen-style';
				doc.head.appendChild( st );
				doc.addEventListener( 'click', tapSheet );
			}
			st.textContent = '.tg-can{cursor:pointer}@media(hover:hover){.tg-can:hover{background:rgba(238,176,64,.38)}}' +
				( 'sheet' !== state.view ? '' :
					'html,body{overflow:hidden!important;background:#fff;}' +
					'.page{margin:0 auto ' + PAGE_GAP + 'px;box-shadow:0 0 0 1px rgba(20,29,51,.10);}' +
					'.page:last-child{margin-bottom:0;}' );
			Array.prototype.forEach.call( doc.querySelectorAll( '.row' ), function ( row ) {
				row.classList.toggle( 'tg-can', !! lineAt( row ) );
			} );
		}

		/** Words only, so a printed label and the engine's compare. */
		function words( s ) { return String( s || '' ).replace( /[\s:]+/g, ' ' ).trim(); }

		/** The change-screen item for a printed row, or '' if it has none. */
		function lineAt( row ) {
			var lbl = row.querySelector( '.lbl' );
			if ( ! lbl || ! state.doc ) { return ''; }
			var label = words( lbl.textContent ), heads = [], best = '', top = 0;
			// Every heading printed above this row in its week, nearest first.
			var cell = row.closest( '.cell' ) || row.ownerDocument;
			Array.prototype.forEach.call( cell.querySelectorAll( '.title,.bar,.subhead,.sec-h,h2,h3,.sub-h' ), function ( h ) {
				if ( h.compareDocumentPosition( row ) & 4 ) { heads.unshift( words( h.textContent ) ); }
			} );
			state.doc.blocks.forEach( function ( b ) {
				var inBlock = heads.indexOf( words( b.title ) );
				( b.entries || [] ).forEach( function ( e ) {
					var name = words( e.label );
					if ( ! e.rule_id || 'zman' === e.kind || ! name || 0 !== label.indexOf( name ) ) { return; }
					var score = 1 + name.length / 1000 + ( inBlock > -1 ? 4 - inBlock / 100 : 0 ) +
						( e.section && words( e.section ) === heads[0] ? 2 : 0 );
					if ( score > top ) {
						top = score;
						best = D.isDayLine( e ) && dayGroups( b )[ e.label ] ? blockKey( b ) + '|=' + e.label : blockKey( b ) + '|' + e.rule_id;
					}
				} );
			} );
			return best;
		}

		function tapSheet( ev ) {
			var row = ev.target.closest && ev.target.closest( '.row' );
			var key = row && lineAt( row );
			if ( ! key ) { return; }
			setScreen( 'change' );
			openItem( key, true );
			// Out of the sheet's frame, so that the keyboard works on what just opened.
			if ( items[ key ] ) { items[ key ].node.firstChild.focus( { preventScroll: true } ); }
		}

		/** Natural pixel size of whatever the pane is showing. */
		function naturalSize( metrics ) {
			if ( 'sheet' !== state.view ) { return { w: C.SIZE[ state.view ][0], h: C.SIZE[ state.view ][1] }; }
			return { w: PAGE_W, h: ( metrics || sheetMetrics() ).height };
		}

		/**
		 * "Fit" fills the pane's width; beside the panel it also keeps the whole
		 * sheet inside the window, because the Shabbos times are at its foot. The
		 * site's own header is allowed for (measured from the top of the document,
		 * so it does not move with scrolling), up to a third of the window.
		 */
		function scale( nat ) {
			nat = nat || naturalSize();
			if ( 'fit' !== state.zoom.mode ) { return state.zoom.scale; }
			var avail = ui.frame.parentNode.clientWidth || nat.w;
			var s = Math.min( avail, FIT_MAX ) / nat.w;
			var vh = document.documentElement.clientHeight || window.innerHeight || 0;
			if ( vh && isWide() ) {
				var above = ui.card.getBoundingClientRect().top + ( window.pageYOffset || 0 );
				var chrome = ui.frame.getBoundingClientRect().top - ui.paneIn.getBoundingClientRect().top +
					2 * parseFloat( getComputedStyle( ui.pane ).paddingTop );
				s = Math.min( s, Math.max( FIT_MIN_H, vh - Math.min( Math.max( 0, above ), vh * 0.35 ) - chrome ) / nat.h );
			}
			return Math.max( 0.15, s );
		}

		function fit() {
			if ( ! ui.frame.offsetParent ) { return; }   // the sheet is not on this screen
			var sheet = 'sheet' === state.view;
			var metrics = sheet ? sheetMetrics() : null;
			var nat = naturalSize( metrics ), s = scale( nat );
			// The iframe holds the whole document (so nothing scrolls inside it)
			// and, for the paper sheet, is lifted under the frame's crop.
			ui.preview.style.width = nat.w + 'px';
			ui.preview.style.height = ( sheet ? metrics.full : nat.h ) + 'px';
			ui.preview.style.transform = 'scale(' + s + ')';
			ui.preview.style.marginTop = sheet ? ( -metrics.shift * s ) + 'px' : '0';
			// floor, not ceil: a sub-pixel overshoot would put a scrollbar under a
			// preview that is meant to be exactly fitted.
			ui.frame.style.width = Math.floor( nat.w * s ) + 'px';
			ui.frame.style.height = Math.floor( nat.h * s ) + 'px';
			ui.zoomVal.textContent = Math.round( s * 100 ) + '%';
		}

		/**
		 * The sheet's own fit-to-page script settles asynchronously, after web
		 * fonts load. Re-measure once it flags data-ttcc-fitted.
		 */
		function settleSheet() {
			var tries = 0;
			( function settle() {
				var doc = frameDoc();
				if ( doc && doc.documentElement && '1' === doc.documentElement.getAttribute( 'data-ttcc-fitted' ) ) {
					decorate();
					fit();
				} else if ( tries++ < 100 ) {
					setTimeout( settle, tries < 40 ? 25 : 100 );
				}
			} )();
		}

		/** The sheet as the current view shows it. */
		function dressed( html, view ) { return 'sheet' === view ? html : C.apply( html, view ); }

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
			var was = parser.parseFromString( state.shown, 'text/html' );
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
			state.html = html;
			var next = dressed( html, state.view );
			if ( next === state.shown ) { return; }
			var patched = patchHtml( next );
			state.shown = next;
			if ( patched ) {
				decorate();
				fit();
				return;
			}
			state.htmlReady = false;
			ui.preview.setAttribute( 'scrolling', 'no' );
			ui.preview.onload = function () {
				state.htmlReady = true;
				decorate();
				fit();
				settleSheet();
			};
			ui.preview.srcdoc = next;
		}

		function setView( view ) {
			state.view = view;
			state.zoom.mode = 'fit';       // a new shape starts fitted
			qa( '[data-view]' ).forEach( function ( b ) {
				b.setAttribute( 'aria-pressed', String( b.dataset.view === view ) );
			} );
			syncSend();
			if ( state.html ) { showHtml( state.html ); }
			fit();
		}

		/** The main button deals with what the preview shows; the rest sit under it. */
		function syncSend() {
			var name = { square: 'Square', portrait: 'Portrait', sheet: 'Sheet' }[ state.view ];
			role( 'send-label' ).textContent = t9n[ ( canCopy() && 'sheet' !== state.view ? 'copy' : 'get' ) + name ];
			qa( '.tg-image-only' ).forEach( function ( b ) { b.hidden = 'sheet' === state.view; } );
		}

		/** A small live picture of a sheet: the same HTML, scaled down. */
		function mini( host, html, view ) {
			var next = dressed( html, view );
			if ( host.ttccHtml === next ) { return; }
			host.ttccHtml = next;
			var size = 'sheet' === view ? [ PAGE_W, PAGE_H ] : C.SIZE[ view ];
			var f = host.firstChild;
			if ( ! f ) {
				f = host.appendChild( document.createElement( 'iframe' ) );
				f.setAttribute( 'scrolling', 'no' );
				f.setAttribute( 'aria-hidden', 'true' );
				f.tabIndex = -1;
			}
			var s = host.clientWidth / size[0];
			f.style.cssText = 'width:' + size[0] + 'px;height:' + size[1] + 'px;transform:scale(' + s + ')';
			f.srcdoc = next;
		}

		// --- getting sheets --------------------------------------------------

		/** Drop entries past `ttl`, then the oldest beyond KEEP. */
		function prune( cache, ttl ) {
			Object.keys( cache ).sort( function ( a, b ) { return cache[ b ].at - cache[ a ].at; } )
				.forEach( function ( key, i ) {
					if ( i >= KEEP || Date.now() - cache[ key ].at > ttl ) { delete cache[ key ]; }
				} );
		}

		/** A sheet already here, if every week on it is one this page holds. */
		function held( at ) {
			var body = payload( true, at );
			return body.known.length === at.weeks ? state.previews[ stable( body ) ] : null;
		}

		function fetchSheet( at ) {
			var weeks = rangeWeeks( at );
			var mine = function () {
				return stable( [ onlyWeeks( state.overrides.lines, weeks ), onlyWeeks( noteEdits(), weeks ), state.template, state.layout ] );
			};
			var before = mine();
			return api( '/preview', payload( false, at ) ).then( function ( data ) {
				// Edited (or restyled) while this was on its way: a newer request has it.
				if ( mine() !== before ) { return null; }
				Object.keys( data.saved || {} ).forEach( function ( week ) { adopt( week, data.saved[ week ] ); } );
				rememberOriginals( data );
				prune( state.previews, HOLD_MS );
				state.previews[ stable( payload( true, at ) ) ] = { data: data, at: Date.now() };
				return data;
			} );
		}

		var refreshTimer = null;
		function scheduleRefresh() {
			clearTimeout( refreshTimer );
			refreshTimer = setTimeout( refresh, DEBOUNCE_MS );
		}

		var seq = 0;
		function refresh() {
			clearTimeout( refreshTimer );
			var mine = ++seq, at = here();
			var hit = held( at );
			if ( hit ) {
				applyPreview( hit.data );
				if ( Date.now() - hit.at < FRESH_MS && payload().known.length === at.weeks ) { return Promise.resolve(); }
			}
			if ( ! hit ) { setBusy( true, t9n.building ); }
			return fetchSheet( at ).then( function ( data ) {
				if ( ! hit ) { setBusy( false ); }
				// A quick run of changes can land out of order; only the newest wins.
				if ( ! data || mine !== seq ) { return; }
				clearFail();
				applyPreview( data );
			} ).catch( function ( e ) {
				if ( ! hit ) { setBusy( false ); }
				if ( mine !== seq ) { return; }
				fail( why( e, t9n.previewFailed ) );
			} );
		}

		function applyPreview( data ) {
			state.doc = data.doc;
			rememberOriginals( data );
			showHtml( data.html );
			renderHome();
			if ( 'change' === state.screen ) { buildEditor(); }
			if ( 'send' === state.screen ) { drawBands(); }
			ui.engine.textContent = data.engine_version ? ( 'engine ' + data.engine_version ) : '';
			syncControls();
			loadAhead();
		}

		/**
		 * Fetch the weeks somebody is likely to want next, one at a time and only
		 * while nothing else is going on: what the arrows lead to, then the rest
		 * of the "Other weeks" list when there is room to show it.
		 */
		var aheadTimer = null;
		function loadAhead() {
			clearTimeout( aheadTimer );
			var mine = seq;
			var first = [ 7, -7 ].map( function ( n ) { return { start: addDays( state.start, n ), weeks: state.weeks }; } );
			var cards = drawWeeks();
			( function next( queue ) {
				aheadTimer = setTimeout( function () {
					if ( mine !== seq || state.busy || Date.now() < state.quiet || document.hidden ) { return; }
					queue = queue.filter( function ( at ) { return ! held( at ); } );
					if ( ! queue.length ) { return; }
					fetchSheet( queue[0] ).then( function () {
						if ( mine !== seq ) { return; }
						drawWeeks();
						next( queue.slice( 1 ) );
					} ).catch( function ( e ) {
						// A week outside the range is simply not offered; "too many" means stop asking.
						if ( 429 === e.status ) { state.quiet = Date.now() + HOLD_MS; return; }
						next( queue.slice( 1 ) );
					} );
				}, 120 );
			} )( first.concat( cards ) );
		}

		/** The "Other weeks" list. Returns the weeks it still needs. */
		function drawWeeks() {
			if ( ! ui.weeksList.offsetParent ) { return []; }
			var from = sundayOf( state.start );
			return WEEK_CARDS.map( function ( n, i ) {
				var at = { start: addDays( from, n < 0 ? n : n + ( state.weeks - 1 ) * 7 ), weeks: 1 };
				var hit = held( at ), card = ui.weeksList.children[ i ];
				if ( ! card ) {
					card = button( 'tg-week', '', function () { state.start = card.ttccStart; goWeek(); } );
					card.appendChild( el( 'span', 'tg-mini-sheet' ) );
					card.appendChild( el( 'span', 'tg-week-text' ) );
					ui.weeksList.appendChild( card );
				}
				card.ttccStart = at.start;
				var text = card.lastChild;
				text.textContent = '';
				text.appendChild( el( 'b', '', hit ? docTitle( hit.data.doc ) : ' ' ) );
				text.appendChild( el( 'span', '', dateRange( at.start, addDays( at.start, 6 ) ) ) );
				card.classList.toggle( 'is-waiting', ! hit );
				if ( ! hit ) { return at; }
				var w = docWeeks( hit.data.doc )[0] || {};
				var mark = ( w.shabbos_yom_tov || [] ).concat( w.shabbos_labels || [] );
				if ( mark.length ) { text.appendChild( el( 'span', '', mark.join( ', ' ) ) ); }
				mini( card.firstChild, hit.data.html, 'portrait' );
				return null;
			} ).filter( Boolean );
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

		/** "plag_hamincha" -> "Plag Hamincha". */
		function zmanName( id ) {
			return String( id ).replace( /_(shabbos|yom_tov)$/, '' ).split( '_' ).map( function ( w ) {
				return w.charAt( 0 ).toUpperCase() + w.slice( 1 );
			} ).join( ' ' );
		}

		function boundWarning( time, bound ) {
			if ( ! bound || ! bound.time || ! time ) { return ''; }
			if ( 'not_before' === bound.direction && time < bound.time ) {
				return t9n.earlierThan.replace( '%1$s', zmanName( bound.zman ) ).replace( '%2$s', clockText( bound.time ) );
			}
			if ( 'not_after' === bound.direction && time > bound.time ) {
				return t9n.laterThan.replace( '%1$s', zmanName( bound.zman ) ).replace( '%2$s', clockText( bound.time ) );
			}
			return '';
		}

		// Things that can be opened on the change screen, one at a time.
		var items = {};

		function openItem( key, scroll ) {
			if ( state.open && items[ state.open ] ) { items[ state.open ].set( false ); }
			state.open = key;
			var it = items[ key ];
			if ( ! it ) { return; }
			it.set( true );
			if ( scroll ) { it.node.scrollIntoView( { block: isWide() ? 'nearest' : 'start' } ); }
		}

		/**
		 * One row of the change screen: a name and where it stands, opening to
		 * whatever changes it. `sum()` gives { text, changed, small }.
		 */
		function item( key, name, sum, body ) {
			var node = el( 'div', 'tg-item' );
			var head = button( 'tg-item-head', '', function () { openItem( state.open === key ? '' : key ); } );
			head.setAttribute( 'data-f', key );
			var title = head.appendChild( el( 'span', 'tg-item-name', name ) );
			var tag = title.appendChild( el( 'span', 'tg-tag' ) );
			var value = head.appendChild( el( 'span', 'tg-item-sum' ) );
			node.appendChild( head );
			var inner = node.appendChild( el( 'div', 'tg-item-body' ) );
			var it = { node: node };
			it.sync = function () {
				var s = sum();
				value.textContent = s.text;
				head.classList.toggle( 'is-long', !! s.small );
				tag.textContent = s.changed || '';
				tag.hidden = ! s.changed;
			};
			it.set = function ( on ) {
				node.classList.toggle( 'is-open', on );
				head.setAttribute( 'aria-expanded', String( on ) );
				inner.hidden = ! on;
				inner.textContent = '';
				if ( on ) { inner.appendChild( body( it ) ); }
			};
			items[ key ] = it;
			it.sync();
			it.set( state.open === key );
			return node;
		}

		/** A time, large, with steps either side; press it to type one. */
		function stepper( value, label, id, change, remove ) {
			var wrap = el( 'div', 'tg-stepper' );
			var face = button( 'tg-clock', '', type );
			face.setAttribute( 'data-f', id );
			function paint() {
				var c = clock( value );
				face.textContent = c[0];
				face.appendChild( el( 'small', '', c[1] ) );
				face.setAttribute( 'aria-label', label + ' ' + c.join( '' ) + '. ' + t9n.typeTime );
			}
			function set( v ) { value = v; paint(); change( v ); }
			function type() {
				var input = el( 'input', 'tg-clock-input' );
				input.type = 'time';
				input.value = value;
				input.setAttribute( 'aria-label', label + ' ' + t9n.time );
				input.addEventListener( 'input', function () { if ( input.value ) { set( input.value ); } } );
				input.addEventListener( 'keydown', function ( e ) { if ( 'Enter' === e.key ) { input.blur(); } } );
				input.addEventListener( 'blur', function () {
					if ( input.parentNode ) { wrap.replaceChild( face, input ); }
				} );
				wrap.replaceChild( input, face );
				input.focus();
				// Touch gets the device's own wheel. With a keyboard, Chrome's pop-up would
				// swallow the typing.
				if ( window.matchMedia( '(pointer: coarse)' ).matches ) {
					try { input.showPicker(); } catch ( e ) { /* opens by itself */ }
				}
			}
			function step( n ) {
				var b = button( 'tg-by', ( n < 0 ? '−' : '+' ) + Math.abs( n ), function () { set( shift( value, n ) ); } );
				b.setAttribute( 'aria-label', ( n < 0 ? t9n.earlier : t9n.later ).replace( '%d', Math.abs( n ) ) );
				b.setAttribute( 'data-f', id + n );
				return b;
			}
			[ -5, -1 ].forEach( function ( n ) { wrap.appendChild( step( n ) ); } );
			paint();
			wrap.appendChild( face );
			[ 1, 5 ].forEach( function ( n ) { wrap.appendChild( step( n ) ); } );
			if ( remove ) {
				var x = button( 'tg-text-btn tg-stepper-x', t9n.removeTime, remove );
				wrap.appendChild( x );
			}
			return wrap;
		}

		/** One line that stands alone (Erev Shabbos, Shabbos, Yom Tov, added lines). */
		function lineItem( entry, bkey ) {
			var rid = entry.rule_id, key = bkey + '|' + rid;
			var added = 0 === rid.indexOf( 'add:' );
			var timed = 'freetext' !== entry.kind && 'notice' !== entry.kind && !! entry.time;
			var now = entry.time;
			var calc = ( state.calculated[ bkey ] || [] ).filter( function ( e ) { return e.rule_id === rid; } )[0];

			function ov() { return state.overrides.lines[ key ]; }
			function setOv( v ) {
				if ( v ) { state.overrides.lines[ key ] = v; } else { delete state.overrides.lines[ key ]; }
				edited();
			}
			var name = entry.label + ( entry.day_spec ? ' ' + entry.day_spec : '' );
			return item( key, name, function () {
				return { text: timed ? clockText( now ) : '', changed: added ? t9n.tagAdded : ( ov() || 'override' === entry.source ) ? t9n.tagAdjusted : '' };
			}, function ( it ) {
				var box = el( 'div' ), warn = el( 'p', 'tg-warn' );
				/**
				 * Only warn about a halachic bound on a time somebody typed. The
				 * engine's own lines sometimes sit a minute either side of their
				 * bound by design, and flagging those would read as "you broke it".
				 */
				function check() {
					var o = ov();
					warn.textContent = o && o.time ? boundWarning( now, entry.bound ) : '';
				}
				if ( timed ) {
					box.appendChild( stepper( now, entry.label, key, function ( v ) {
						now = v;
						var next = Object.assign( {}, ov(), { time: v } );
						delete next.suppress;
						if ( calc && calc.time === v && ! added && ! next.day_spec ) { next = null; }
						setOv( next );
						it.sync();
						check();
						back.hidden = ! ov();
						scheduleRefresh();
					} ) );
				}
				box.appendChild( warn );
				var acts = box.appendChild( el( 'div', 'tg-acts' ) );
				acts.appendChild( button( 'tg-line-btn', added ? t9n.deleteLine : t9n.removeLine, function () {
					// Remember a hidden line: once suppressed it is gone from the
					// engine's output, so the editor has to carry it to offer it back.
					if ( ! added ) { state.hiddenLines[ key ] = entry; }
					state.open = '';
					setOv( added ? null : { suppress: true } );
					refresh();
				} ) );
				var back = button( 'tg-line-btn', calc && calc.time ? t9n.backTo.replace( '%s', clockText( calc.time ) ) : t9n.revert, function () {
					setOv( null );
					refresh();
				} );
				back.hidden = added || ! ov();
				acts.appendChild( back );
				check();
				return box;
			} );
		}

		/** Distinct printed section headings in a block, in order. */
		function sectionsOf( block ) {
			var seen = [];
			( block.entries || [] ).forEach( function ( e ) {
				if ( e.section && -1 === seen.indexOf( e.section ) ) { seen.push( e.section ); }
			} );
			return seen;
		}

		/** The "add a line" form. `done` closes it. */
		function addLineForm( block, done ) {
			var form = el( 'div', 'tg-add-form' );

			var rowA = el( 'div', 'tg-row' );
			var labelIn = el( 'input' );
			labelIn.type = 'text';
			labelIn.placeholder = t9n.labelPlaceholder;
			labelIn.setAttribute( 'aria-label', t9n.labelPlaceholder );
			var timeIn = el( 'input' );
			timeIn.type = 'time';
			timeIn.setAttribute( 'aria-label', t9n.time );
			var noTimeWrap = el( 'label', 'tg-check' );
			var noTime = el( 'input' );
			noTime.type = 'checkbox';
			noTimeWrap.appendChild( noTime );
			noTimeWrap.appendChild( document.createTextNode( t9n.noTime ) );
			noTime.addEventListener( 'change', function () { timeIn.hidden = noTime.checked; } );
			rowA.appendChild( labelIn );
			rowA.appendChild( timeIn );
			rowA.appendChild( noTimeWrap );

			var rowB = el( 'div', 'tg-row' );
			var sectionSel = el( 'select' );
			sectionSel.setAttribute( 'aria-label', t9n.section );
			sectionsOf( block ).forEach( function ( s ) {
				var o = el( 'option', '', s );
				o.value = s;
				sectionSel.appendChild( o );
			} );
			var newOpt = el( 'option', '', t9n.newSection );
			newOpt.value = '__new__';
			sectionSel.appendChild( newOpt );
			var newSection = el( 'input' );
			newSection.type = 'text';
			newSection.placeholder = t9n.newSectionPlaceholder;
			newSection.setAttribute( 'aria-label', t9n.newSectionPlaceholder );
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
			posSel.setAttribute( 'aria-label', t9n.position );
			var endOpt = el( 'option', '', t9n.atSectionEnd );
			endOpt.value = '';
			posSel.appendChild( endOpt );
			( block.entries || [] ).forEach( function ( e ) {
				if ( ! e.rule_id ) { return; }
				var o = el( 'option', '', t9n.after + ' ' + ( e.label || e.rule_id ) + ( e.time ? ( ' ' + clockText( e.time ) ) : '' ) );
				o.value = e.rule_id;
				posSel.appendChild( o );
			} );
			rowC.appendChild( posSel );

			var isWeek = ( 'day' !== block.type );
			var daysIn = null;
			if ( isWeek ) {
				daysIn = el( 'input' );
				daysIn.type = 'text';
				daysIn.placeholder = t9n.daysPlaceholder;
				daysIn.setAttribute( 'aria-label', t9n.daysPlaceholder );
				rowC.appendChild( daysIn );
			}

			var rowD = el( 'div', 'tg-row tg-row-end' );
			var cancel = el( 'button', 'tg-line-btn', t9n.cancel );
			cancel.type = 'button';
			var save = el( 'button', 'tg-solid-btn', t9n.add );
			save.type = 'button';
			rowD.appendChild( cancel );
			rowD.appendChild( save );

			cancel.addEventListener( 'click', done );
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
				done();
				refresh();
			} );

			form.appendChild( rowA );
			form.appendChild( rowB );
			form.appendChild( rowC );
			form.appendChild( rowD );
			return form;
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
			wrap.appendChild( el( 'h5', 'tg-section', t9n.hiddenLines ) );
			keys.forEach( function ( key ) {
				var was = state.hiddenLines[ key ] || calc[ key.slice( prefix.length ) ] || {};
				var row = el( 'div', 'tg-line' );
				var label = el( 'div', 'tg-line-label' );
				label.appendChild( document.createTextNode( was.label || key.slice( prefix.length ) ) );
				if ( was.day_spec ) { label.appendChild( el( 'span', 'tg-line-days', ' ' + was.day_spec ) ); }
				if ( was.time ) { label.appendChild( el( 'span', 'tg-line-days', ' ' + clockText( was.time ) ) ); }
				row.appendChild( label );
				var restore = el( 'button', 'tg-line-btn', t9n.restoreLine );
				restore.type = 'button';
				restore.addEventListener( 'click', function () {
					delete state.overrides.lines[ key ];
					delete state.hiddenLines[ key ];
					edited();
					refresh();
				} );
				row.appendChild( restore );
				wrap.appendChild( row );
			} );
			return wrap;
		}

		function notesEditor( block ) {
			var key = blockKey( block );
			var wrap = el( 'div', 'tg-notes' );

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
				ta.setAttribute( 'aria-label', t9n.noteText );
				ta.addEventListener( 'input', function () {
					entry().added[ i ] = ta.value;
					edited();
					scheduleRefresh();
				} );
				var del = el( 'button', 'tg-line-btn tg-note-x', '×' );
				del.type = 'button';
				del.title = t9n.removeNote;
				del.setAttribute( 'aria-label', t9n.removeNote );
				del.addEventListener( 'click', function () {
					entry().added.splice( i, 1 );
					edited();
					refresh();
				} );
				line.appendChild( ta );
				line.appendChild( del );
				wrap.appendChild( line );
			} );

			var add = el( 'button', 'tg-line-btn', t9n.addNote );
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
			return docWeeks( state.doc );
		}

		/** The set-up switch: the same setting, for every week on the sheet. */
		function syncSchedule() {
			var blocks = weekBlocks();
			var all = blocks.length && blocks.every( function ( b ) { return isHoliday( b, b.school_holidays || [] ); } );
			var none = ! blocks.some( function ( b ) { return ( b.school_holidays || [] ).length; } );
			var some = ui.schedule.querySelector( '[value="some"]' );
			some.hidden = some.disabled = none || all;
			ui.schedule.value = none ? 'regular' : all ? 'holiday' : 'some';
			ui.schedule.disabled = ! blocks.length;
		}

		function setSchedule( which ) {
			weekBlocks().forEach( function ( b ) {
				setSchool( b, 'holiday' === which ? SCHOOL_DAYS.slice() : [] );
			} );
			edited();
			refresh();
		}

		function schoolItem( block ) {
			var key = blockKey( block ) + '|school_holidays';
			var mine = state.overrides.lines[ key ];
			var on = ( ( mine && mine.days ) || block.school_holidays || [] ).slice();
			return item( key, t9n.schoolHolidays, function () {
				return { text: on.length ? D.collapse( on ) : t9n.schoolNone, changed: mine ? t9n.tagAdjusted : '' };
			}, function ( it ) {
				var box = el( 'div' );
				box.appendChild( el( 'p', 'tg-hint', t9n.schoolHint ) );
				var days = box.appendChild( el( 'div', 'tg-daybar' ) );
				function paint() {
					Array.prototype.forEach.call( days.children, function ( b, i ) {
						b.setAttribute( 'aria-pressed', String( -1 !== on.indexOf( SCHOOL_DAYS[ i ] ) ) );
					} );
					all.textContent = isHoliday( block, on ) ? t9n.schoolNone : t9n.schoolAll;
				}
				function commit() {
					setSchool( block, on );
					mine = state.overrides.lines[ key ];
					edited();
					paint();
					it.sync();
					scheduleRefresh();
				}
				SCHOOL_DAYS.forEach( function ( d ) {
					var b = days.appendChild( button( 'tg-day', d, function () {
						on = SCHOOL_DAYS.filter( function ( x ) { return ( -1 !== on.indexOf( x ) ) !== ( x === d ); } );
						commit();
					} ) );
					b.setAttribute( 'data-f', key + d );
				} );
				var all = button( 'tg-line-btn', '', function () {
					on = isHoliday( block, on ) ? [] : SCHOOL_DAYS.slice();
					commit();
				} );
				box.appendChild( el( 'div', 'tg-acts' ) ).appendChild( all );
				paint();
				return box;
			} );
		}

		/**
		 * One tefilla of the week. Pick a day, or the whole run of days that share
		 * their calculated times, and change the times for just those. What that
		 * means in sheet lines is day-times.js's job.
		 */
		function dayItem( block, group ) {
			var bkey = blockKey( block );
			var key = bkey + '|=' + group.label;
			var idPrefix = 'add:day-' + group.label.replace( /[^A-Za-z0-9]/g, '' ).slice( 0, 30 ) + '-';
			var all = [];
			group.calc.concat( group.now ).forEach( function ( e ) { all = all.concat( D.expand( e.day_spec ) ); } );
			var calcTable = D.byDay( group.calc, all );
			var table = D.byDay( group.now, all );
			var days = Object.keys( table ).length ? D.expand( D.collapse( Object.keys( table ) ) ) : [];
			var runs = D.rows( calcTable, [] ).map( function ( r ) { return r.days; } );

			function changed( d ) { return stable( table[ d ] ) !== stable( calcTable[ d ] ); }
			function anyChanged() { return days.some( changed ); }

			/** Drop every edit this tefilla owns. */
			function clear() {
				group.calc.concat( group.now ).forEach( function ( e ) {
					delete state.overrides.lines[ bkey + '|' + e.rule_id ];
				} );
				blockLines( bkey ).forEach( function ( k ) {
					if ( 0 === k.indexOf( bkey + '|' + idPrefix ) ) { delete state.overrides.lines[ k ]; }
				} );
			}

			function warnings() {
				var msgs = [];
				days.forEach( function ( d ) {
					table[ d ].forEach( function ( t ) {
						if ( -1 !== calcTable[ d ].indexOf( t ) ) { return; }   // the engine's own
						group.calc.forEach( function ( e ) {
							if ( -1 === D.expand( e.day_spec ).indexOf( d ) ) { return; }
							var m = boundWarning( t, e.bound );
							if ( m && -1 === msgs.indexOf( m ) ) { msgs.push( m ); }
						} );
					} );
				} );
				return msgs.join( ' ' );
			}

			return item( key, group.label, function () {
				return {
					text: D.rows( table, [] ).map( function ( r ) {
						return D.collapse( r.days ) + ' ' + ( r.times.length ? clockList( r.times ) : t9n.noMinyan );
					} ).join( '\n' ),
					small: true,
					changed: anyChanged() ? t9n.tagAdjusted : ''
				};
			}, function ( it ) {
				var box = el( 'div' );
				var sel = ( state.days[ key ] || [] ).filter( function ( d ) { return table[ d ]; } );
				if ( ! sel.length ) {
					sel = runs.slice().sort( function ( a, b ) { return b.length - a.length; } )[0] || days;
				}
				var bar = el( 'div', 'tg-daybar' ), sets = el( 'div', 'tg-sets' ), mixed = el( 'p', 'tg-hint' );
				var list = el( 'div', 'tg-steppers' ), warn = el( 'p', 'tg-warn' ), acts = el( 'div', 'tg-acts' );
				if ( days.length > 1 ) {
					box.appendChild( sets );
					box.appendChild( bar );
				}
				[ mixed, list, warn, acts ].forEach( function ( n ) { box.appendChild( n ); } );

				function pick( to ) {
					sel = to;
					state.days[ key ] = to;
					draw();
					paint();
				}
				days.forEach( function ( d ) {
					var b = bar.appendChild( button( 'tg-day', '', function () { pick( [ d ] ); } ) );
					b.setAttribute( 'data-f', key + d );
				} );
				var wide = runs.filter( function ( r ) { return r.length > 1; } );
				wide.forEach( function ( r ) {
					var b = sets.appendChild( button( 'tg-set', r.length === days.length ? t9n.allDays : D.collapse( r ), function () { pick( r ); } ) );
					b.setAttribute( 'data-f', key + r.join() );
				} );

				function paint() {
					days.forEach( function ( d, i ) {
						var b = bar.children[ i ];
						b.textContent = '';
						b.appendChild( el( 'b', '', d.replace( '.', '' ) ) );
						( table[ d ].length ? table[ d ] : [ '' ] ).forEach( function ( t ) {
							b.appendChild( el( 'span', '', t ? clock( t )[0] : '–' ) );
						} );
						b.setAttribute( 'aria-pressed', String( -1 !== sel.indexOf( d ) ) );
						b.classList.toggle( 'is-changed', changed( d ) );
					} );
					wide.forEach( function ( r, i ) { sets.children[ i ].setAttribute( 'aria-pressed', String( r.join() === sel.join() ) ); } );
					mixed.textContent = sel.some( function ( d ) { return stable( table[ d ] ) !== stable( table[ sel[0] ] ); } ) ? t9n.mixedDays : '';
					warn.textContent = warnings();
					back.hidden = ! sel.some( changed );
					none.hidden = ! table[ sel[0] ].length;
				}

				var times = [];
				function commit( now ) {
					var set = times.filter( function ( t, i ) { return times.indexOf( t ) === i; } ).sort();
					sel.forEach( function ( d ) { table[ d ] = set.slice(); } );
					write( now );
				}
				function write( now ) {
					clear();
					var edits = D.plan( group.calc, table, idPrefix );
					Object.keys( edits ).forEach( function ( rid ) {
						state.overrides.lines[ bkey + '|' + rid ] = edits[ rid ];
					} );
					edited();
					it.sync();
					paint();
					if ( now ) { refresh(); } else { scheduleRefresh(); }
				}

				function draw() {
					times = table[ sel[0] ].slice();
					list.textContent = '';
					if ( ! times.length ) { list.appendChild( el( 'p', 'tg-hint', t9n.noMinyan ) ); }
					times.forEach( function ( t, i ) {
						list.appendChild( stepper( t, group.label + ' ' + D.collapse( sel ), key + '#' + i, function ( v ) {
							times[ i ] = v;
							commit( false );
						}, times.length > 1 ? function () {
							times.splice( i, 1 );
							commit( true );
							draw();
						} : null ) );
					} );
				}

				acts.appendChild( button( 'tg-line-btn', t9n.addTime, function () {
					times.push( times.length ? shift( times[ times.length - 1 ], 60 ) : ( calcTable[ sel[0] ][0] || '12:00' ) );
					commit( true );
					draw();
				} ) );
				var none = acts.appendChild( button( 'tg-line-btn', t9n.noMinyan, function () {
					times = [];
					commit( true );
					draw();
				} ) );
				var back = acts.appendChild( button( 'tg-line-btn', t9n.revert, function () {
					sel.forEach( function ( d ) { table[ d ] = calcTable[ d ].slice(); } );
					write( true );
					draw();
				} ) );
				draw();
				paint();
				return box;
			} );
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

		function blockTitle( block ) {
			return block.parsha || block.title || ( ( block.weekday || '' ) + ' ' + ( block.hebrew_date || '' ) ).trim();
		}

		function buildBlock( block, alone ) {
			var wrap = el( 'section', 'tg-block' );
			var bkey = blockKey( block );
			if ( ! alone ) {
				wrap.appendChild( el( 'h4', 'tg-block-title', blockTitle( block ) ) );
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

			// Astronomical times are calculated and cannot be changed, so they are
			// left to the sheet; a heading with nothing else under it goes too.
			var section = null;
			entries.forEach( function ( entry ) {
				if ( 'zman' === entry.kind || ! entry.rule_id ) { return; }
				var grouped = -1 !== shown.indexOf( entry.rule_id );
				if ( grouped && drawn[ entry.label ] ) { return; }
				var sec = entry.section || '';
				if ( sec !== section ) {
					section = sec;
					if ( sec ) { wrap.appendChild( el( 'h5', 'tg-section', sec ) ); }
				}
				if ( grouped ) { drawn[ entry.label ] = true; }
				wrap.appendChild( grouped ? dayItem( block, groups[ entry.label ] ) : lineItem( entry, bkey ) );
			} );

			var hidden = hiddenLinesGroup( block, shown );
			if ( hidden ) { wrap.appendChild( hidden ); }

			wrap.appendChild( el( 'h5', 'tg-section', t9n.rest ) );
			if ( 'week' === block.type ) { wrap.appendChild( schoolItem( block ) ); }
			wrap.appendChild( item( bkey + '|+line', t9n.addLine, function () { return { text: '' }; }, function () {
				return addLineForm( block, function () { openItem( '' ); } );
			} ) );
			wrap.appendChild( item( bkey + '|+notes', t9n.notes, function () {
				var n = ( block.notes || [] ).length;
				return { text: n ? String( n ) : t9n.schoolNone, changed: noteEdits()[ bkey ] ? t9n.tagAdjusted : '' };
			}, function () { return notesEditor( block ); } ) );
			var held = 'week' === block.type && state.saved[ block.civil_start ] && state.saved[ block.civil_start ].rec;
			if ( held && held.versions.length ) { wrap.appendChild( versionPicker( block.civil_start, held ) ); }
			return wrap;
		}

		/** Is somebody mid-way through typing in this block? */
		function inUse( node ) {
			var a = document.activeElement;
			if ( node.querySelector( '.tg-add-form' ) ) { return true; }
			return !! a && node.contains( a ) && ( 'TEXTAREA' === a.tagName ||
				( 'INPUT' === a.tagName && 'checkbox' !== a.type ) );
		}

		/** Swap a rebuilt block in, keeping the keyboard where it was. */
		function swap( body, node, old ) {
			var a = document.activeElement;
			var f = a && old.contains( a ) ? a.getAttribute( 'data-f' ) : '';
			body.replaceChild( node, old );
			if ( ! f ) { return; }
			Array.prototype.some.call( node.querySelectorAll( '[data-f]' ), function ( n ) {
				if ( n.getAttribute( 'data-f' ) !== f ) { return false; }
				n.focus( { preventScroll: true } );
				return true;
			} );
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
				body.textContent = '';
				built = {};
				body.appendChild( el( 'p', 'tg-empty', t9n.nothingToEdit ) );
				return;
			}
			var at = body.firstChild;
			blocks.forEach( function ( block ) {
				var key = blockKey( block ), old = built[ key ];
				var held = state.saved[ block.civil_start ] && state.saved[ block.civil_start ].rec;
				var sig = stable( [ block, onlyBlock( state.overrides.lines, key + '|' ), blocks.length,
					state.overrides.notes[ key ], state.originalNotes[ key ], held && held.rev ] );
				if ( old && old.sig !== sig && inUse( old.node ) ) {
					waiting = true;
				} else if ( ! old || old.sig !== sig ) {
					var node = buildBlock( block, 1 === blocks.length );
					if ( old && old.node.parentNode === body ) {
						if ( at === old.node ) { at = node; }
						swap( body, node, old.node );
					}
					old = { sig: sig, node: node };
				}
				next[ key ] = old;
				if ( old.node === at ) { at = at.nextSibling; }
				else { body.insertBefore( old.node, at ); }
			} );
			while ( at ) { var gone = at; at = at.nextSibling; body.removeChild( gone ); }
			built = next;

			// More than one week or day on the sheet: a way straight to each.
			var jump = role( 'jump' );
			jump.hidden = blocks.length < 2;
			jump.textContent = '';
			blocks.forEach( function ( block ) {
				jump.appendChild( button( 'tg-line-btn', blockTitle( block ), function () {
					next[ blockKey( block ) ].node.scrollIntoView( { block: 'start' } );
				} ) );
			} );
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

		// --- sending ---------------------------------------------------------

		/** Can this browser put a picture on the clipboard? (It needs https.) */
		function canCopy() {
			return !! ( window.ClipboardItem && navigator.clipboard && navigator.clipboard.write );
		}

		/** Start on a picture that is about to be wanted, so that copying it is quick. */
		function makeReady( variant ) {
			if ( ( canCopy() || canShare() ) && state.html && Date.now() > state.quiet ) {
				shareFile( variant ).catch( function () { /* said when it is asked for */ } );
			}
		}

		/**
		 * Copy a picture, ready to paste into a chat. The clipboard is given the
		 * promise of the file, not the file: browsers only allow copying straight
		 * after a press, and the picture may still be on its way.
		 */
		function copyImage( variant ) {
			if ( ! canCopy() ) { download( 'png', variant ); return; }
			var made = shareFile( variant ), failed = null;
			made.catch( function ( e ) { failed = e; } );
			setBusy( true, t9n.copying );
			var write;
			try { write = navigator.clipboard.write( [ new ClipboardItem( { 'image/png': made } ) ] ); }
			catch ( e ) { write = Promise.reject( e ); }
			write.then( function () {
				setBusy( false );
				clearFail();
				say( t9n.imageCopied );
			} ).catch( function () {
				setBusy( false );
				if ( failed ) { fail( why( failed, t9n.imageFailed ) ); return; }
				download( 'png', variant );
				say( t9n.cannotCopy );
			} );
		}

		/** Can this device hand a picture straight to another app? Phones can. */
		var shares = null;
		function canShare() {
			if ( null === shares ) {
				shares = false;
				try {
					shares = window.matchMedia( '(pointer: coarse)' ).matches && !! navigator.canShare &&
						navigator.canShare( { files: [ new File( [ '' ], 'a.png', { type: 'image/png' } ) ] } );
				} catch ( e ) { /* no */ }
			}
			return shares;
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

		/** The finished picture as a file, made by the service and kept for a while. */
		function shareFile( variant ) {
			prune( state.files, HOLD_MS );
			var key = variant + '|' + stable( payload( true ) );
			if ( state.files[ key ] ) { return state.files[ key ].file; }
			var form = new FormData();
			var fields = exportFields( 'png', variant, true );
			Object.keys( fields ).forEach( function ( name ) { form.append( name, fields[ name ] ); } );
			var rec = { at: Date.now(), ready: null };
			rec.file = fetch( cfg.ajaxUrl, { method: 'POST', body: form, credentials: 'same-origin' } ).then( function ( res ) {
				var type = res.headers.get( 'Content-Type' ) || '';
				if ( ! res.ok || 0 !== type.indexOf( 'image/' ) ) {
					return res.text().then( function ( body ) {
						var err = new Error( plainError( body ) || ( 'HTTP ' + res.status ) );
						err.status = res.status;
						throw err;
					} );
				}
				return res.blob();
			} ).then( function ( blob ) {
				rec.ready = new File( [ blob ], 'ttcc-times-' + state.start + '-' + variant + '.png', { type: 'image/png' } );
				return rec.ready;
			} );
			rec.file.catch( function () { delete state.files[ key ]; } );
			state.files[ key ] = rec;
			return rec.file;
		}

		/**
		 * Share a picture through the phone's own share sheet. Phones only allow sharing straight after a tap, so
		 * if making the picture took too long, ask for one more.
		 */
		function shareImage( variant ) {
			setBusy( true, t9n.buildingImage );
			shareFile( variant ).then( function ( file ) {
				setBusy( false );
				return navigator.share( { files: [ file ] } );
			}, function ( e ) {
				setBusy( false );
				fail( why( e, t9n.imageFailed ) );
			} ).catch( function ( e ) {
				if ( 'NotAllowedError' === e.name ) { say( t9n.tapAgain ); }
				else if ( 'AbortError' !== e.name ) { download( 'png', variant ); }
			} );
		}

		function drawBands() {
			if ( ! state.html ) { return; }
			qa( '[data-mini]' ).forEach( function ( host ) { mini( host, state.html, host.dataset.mini ); } );
		}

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
			say( t9n.preparing );
		}

		// --- WhatsApp text ---------------------------------------------------

		var textKey = '';
		function loadText() {
			var key = stable( payload( true ) );
			if ( key === textKey ) { return; }
			textKey = key;
			ui.waStatus.textContent = t9n.buildingText;
			ui.waText.value = '';
			ui.waMini.textContent = '';
			ui.waOpen.hidden = true;
			api( '/whatsapp', payload( true ) ).then( function ( data ) {
				if ( key !== textKey ) { return; }
				ui.waStatus.textContent = '';
				ui.waText.value = data.text || '';
				ui.waMini.textContent = ui.waText.value.replace( /\*/g, '' ).slice( 0, 220 );
				linkText();
				ui.waText.scrollTop = 0;
			} ).catch( function ( e ) {
				if ( key === textKey ) { textKey = ''; }
				ui.waStatus.textContent = why( e, t9n.textFailed );
			} );
		}

		function linkText() {
			ui.waOpen.hidden = ! ui.waText.value;
			ui.waOpen.href = 'https://wa.me/?text=' + encodeURIComponent( ui.waText.value );
		}

		function copyWhatsApp() {
			var text = ui.waText.value;
			if ( ! text ) { return; }
			var done = function () {
				ui.waStatus.textContent = t9n.copied;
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

		/** After any change of week: show it, from here if it is already here. */
		function goWeek() {
			state.open = '';
			state.days = {};
			syncControls();
			refresh();
		}

		ui.start.addEventListener( 'change', function () {
			var picked = dayOf( ui.start.value );
			if ( ! picked ) { ui.start.value = state.start; return; }
			state.start = picked;
			goWeek();
		} );
		ui.start.addEventListener( 'click', function () { try { ui.start.showPicker(); } catch ( e ) { /* opens by itself */ } } );

		ui.today.addEventListener( 'click', function () {
			state.start = dayOf( cfg.sunday ) || currentSunday();
			goWeek();
		} );

		qa( '[data-nav]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				state.start = addDays( state.start, 7 * parseInt( b.dataset.nav, 10 ) );
				goWeek();
			} );
		} );

		qa( '[data-set]' ).forEach( function ( s ) {
			s.addEventListener( 'change', function () {
				var name = s.dataset.set;
				state[ name ] = 'weeks' === name ? ( parseInt( s.value, 10 ) || 1 ) : s.value;
				goWeek();
			} );
		} );
		ui.schedule.addEventListener( 'change', function () { setSchedule( ui.schedule.value ); } );

		qa( '[data-go]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { setScreen( b.dataset.go ); } );
		} );
		qa( '[data-add]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				var first = state.doc && state.doc.blocks[0];
				setScreen( 'change' );
				if ( first ) { openItem( blockKey( first ) + b.dataset.add, true ); }
			} );
		} );

		ui.reset.addEventListener( 'click', function () {
			if ( ! hasEdits() || ! window.confirm( t9n.confirmReset ) ) { return; }
			rangeWeeks().forEach( function ( week ) { setWeek( week, null ); } );
			edited();
			refresh();
		} );
		ui.save.addEventListener( 'click', save );
		ui.discard.addEventListener( 'click', discard );
		window.addEventListener( 'beforeunload', function ( e ) {
			if ( changeCount( changes() ) ) { e.preventDefault(); e.returnValue = ''; }
		} );

		qa( '[data-export]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { download( b.dataset.export, b.dataset.variant ); } );
		} );
		// Pointing at (or touching) a copy or share button is notice enough to start.
		function readying( b, variant ) {
			[ 'pointerenter', 'pointerdown', 'focus' ].forEach( function ( type ) {
				b.addEventListener( type, function () { if ( 'sheet' !== variant() ) { makeReady( variant() ); } } );
			} );
		}
		var shown = function () { return state.view; };
		qa( '[data-copy]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { copyImage( b.dataset.copy ); } );
			readying( b, function () { return b.dataset.copy; } );
		} );
		qa( '[data-share]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { shareImage( b.dataset.share ); } );
		} );
		role( 'send-shown' ).addEventListener( 'click', function () {
			if ( 'sheet' === state.view ) { download( 'pdf' ); } else { copyImage( state.view ); }
		} );
		readying( role( 'send-shown' ), shown );
		role( 'get-shown' ).addEventListener( 'click', function () { download( 'png', state.view ); } );
		role( 'share-shown' ).addEventListener( 'click', function () { shareImage( state.view ); } );
		root.classList.toggle( 'can-share', canShare() );
		syncSend();

		role( 'wa-copy' ).addEventListener( 'click', copyWhatsApp );
		ui.waText.addEventListener( 'input', linkText );

		qa( '[data-view]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () { setView( b.dataset.view ); } );
		} );
		qa( '[data-zoom]' ).forEach( function ( b ) {
			b.addEventListener( 'click', function () {
				if ( 'fit' === b.dataset.zoom ) {
					state.zoom.mode = 'fit';
				} else {
					state.zoom.scale = Math.max( 0.2, Math.min( 2, scale() + ( '+' === b.dataset.zoom ? 0.1 : -0.1 ) ) );
					state.zoom.mode = 'manual';
				}
				fit();
			} );
		} );

		var fitTimer = null, lastW = 0, lastH = 0;
		function resized() {
			clearTimeout( fitTimer );
			fitTimer = setTimeout( function () {
				// A phone's address bar sliding away changes only the height.
				if ( root.clientWidth === lastW && ( ! isWide() || window.innerHeight === lastH ) ) { return; }
				lastW = root.clientWidth;
				lastH = window.innerHeight;
				fitTitle();
				fit();
				drawWeeks();
			}, 120 );
		}
		window.addEventListener( 'resize', resized );
		if ( window.ResizeObserver ) { new ResizeObserver( resized ).observe( root ); }
		if ( document.fonts && document.fonts.ready ) { document.fonts.ready.then( fitTitle ); }

		root.addEventListener( 'keydown', function ( e ) {
			if ( 'Escape' === e.key && 'home' !== state.screen && 'INPUT' !== e.target.tagName ) { setScreen( 'home' ); }
		} );
		window.addEventListener( 'popstate', function ( e ) { show( ( e.state && e.state.ttccGen ) || 'home' ); } );
		// Reloaded part-way through: start at home, not on a screen with nothing behind it.
		if ( history.state && history.state.ttccGen ) { try { history.replaceState( null, '' ); } catch ( e ) { /* fine */ } }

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
