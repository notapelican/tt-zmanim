/**
 * Day-by-day view of a sheet's weekday lines, for the generator's editor.
 *
 * The sheet stores a time and the days it covers ("Shacharis, Mon.–Fri., 6:15").
 * People change it the other way round: "on Tuesday, Shacharis is at 6:45". This
 * turns one into the other and back: lines -> the times each day has, and the
 * wanted times per day -> the fewest line edits that produce them.
 *
 * Pure data, no DOM and no zmanim: it only moves the engine's own times between
 * days, or carries a time someone typed.
 */
( function ( root, factory ) {
	if ( 'object' === typeof module && module.exports ) { module.exports = factory(); }
	else { root.TTCCDayTimes = factory(); }
}( this, function () {
	'use strict';

	var DAYS = [ 'Sun.', 'Mon.', 'Tues.', 'Wed.', 'Thurs.', 'Fri.' ];

	function inOrder( days ) {
		return DAYS.filter( function ( d ) { return -1 !== days.indexOf( d ); } );
	}

	/** "Mon.–Wed., Fri." -> days; [] when it is not a plain day range. */
	function expand( spec ) {
		var out = [], ok = !! spec;
		String( spec || '' ).split( ', ' ).forEach( function ( part ) {
			var pair = part.split( ' & ' ), run = part.split( '–' );
			if ( 2 === pair.length ) { out = out.concat( pair ); }
			else if ( 2 === run.length ) {
				var a = DAYS.indexOf( run[0] ), b = DAYS.indexOf( run[1] );
				if ( a < 0 || b < a ) { ok = false; return; }
				out = out.concat( DAYS.slice( a, b + 1 ) );
			} else { out.push( part ); }
		} );
		if ( ! ok || out.some( function ( d ) { return -1 === DAYS.indexOf( d ); } ) ) { return []; }
		return inOrder( out );
	}

	/** The engine's own wording for a set of days (assemble.collapse_day_names). */
	function collapse( days ) {
		var runs = [];
		inOrder( days ).forEach( function ( d ) {
			var i = DAYS.indexOf( d ), last = runs[ runs.length - 1 ];
			if ( last && last[1] === i - 1 ) { last[1] = i; } else { runs.push( [ i, i ] ); }
		} );
		return runs.map( function ( r ) {
			if ( r[0] === r[1] ) { return DAYS[ r[0] ]; }
			return DAYS[ r[0] ] + ( 1 === r[1] - r[0] ? ' & ' : '–' ) + DAYS[ r[1] ];
		} ).join( ', ' );
	}

	/** Can this line be shown by day? A plain time on plain days, nothing else. */
	function isDayLine( e ) {
		return !! ( e && e.rule_id && 'zman' !== e.kind && ! e.qualifier && ! e.date &&
			/^\d\d:\d\d$/.test( e.time || '' ) && expand( e.day_spec ).length );
	}

	/** lines -> { "Mon.": ["06:15","07:30"], … } with every day of `days` present. */
	function byDay( lines, days ) {
		var out = {};
		( days || [] ).forEach( function ( d ) { out[ d ] = []; } );
		lines.forEach( function ( e ) {
			expand( e.day_spec ).forEach( function ( d ) {
				out[ d ] = out[ d ] || [];
				if ( -1 === out[ d ].indexOf( e.time ) ) { out[ d ].push( e.time ); }
			} );
		} );
		Object.keys( out ).forEach( function ( d ) { out[ d ].sort(); } );
		return out;
	}

	/** Days with the same times share a row, except those in `apart`. */
	function rows( table, apart ) {
		var out = [], at = {};
		inOrder( Object.keys( table ) ).forEach( function ( d ) {
			var own = -1 !== ( apart || [] ).indexOf( d );
			var key = own ? d : table[ d ].join();
			if ( undefined === at[ key ] ) {
				at[ key ] = out.length;
				out.push( { days: [], times: table[ d ].slice(), apart: own } );
			}
			out[ at[ key ] ].days.push( d );
		} );
		return out;
	}

	function minutes( t ) { return parseInt( t, 10 ) * 60 + parseInt( t.slice( 3 ), 10 ); }

	/**
	 * The fewest edits that turn the calculated lines into `table`.
	 *
	 * calc:  the calculated lines of one tefilla, in sheet order.
	 * id:    prefix for lines that have to be added (deterministic, so saving the
	 *        same change twice never adds it twice).
	 * Returns { rule_id: {time?, day_spec?} | {suppress:true} | <added line> },
	 * with nothing for a line that stays as calculated.
	 */
	function plan( calc, table, id ) {
		var want = {};
		Object.keys( table ).forEach( function ( d ) {
			table[ d ].forEach( function ( t ) { ( want[ t ] = want[ t ] || [] ).push( d ); } );
		} );
		var base = calc.map( function ( e, i ) {
			return { i: i, line: e, days: expand( e.day_spec ), time: null, got: null };
		} );
		function shared( a, b ) { return a.filter( function ( d ) { return -1 !== b.indexOf( d ); } ); }

		// 1. A calculated line whose time is still wanted keeps it, on the days it
		//    already covers; days it did not cover go to the first such line.
		Object.keys( want ).sort().forEach( function ( t ) {
			var mine = base.filter( function ( b ) { return b.line.time === t; } );
			if ( ! mine.length ) { return; }
			var left = want[ t ].slice();
			mine.forEach( function ( b ) {
				var take = shared( left, b.days );
				if ( take.length ) {
					b.time = t;
					b.got = take;
					left = left.filter( function ( d ) { return -1 === take.indexOf( d ); } );
				}
			} );
			if ( left.length ) {
				var host = mine.filter( function ( b ) { return b.got; } )[0] || mine[0];
				host.time = t;
				host.got = ( host.got || [] ).concat( left );
			}
			delete want[ t ];
		} );

		// 2. Remaining times move the spare lines: most shared days first, then the
		//    smallest change of time.
		var pairs = [];
		Object.keys( want ).forEach( function ( t ) {
			base.forEach( function ( b ) {
				if ( ! b.got ) {
					pairs.push( {
						t: t, b: b, days: shared( want[ t ], b.days ).length,
						gap: Math.abs( minutes( t ) - minutes( b.line.time ) )
					} );
				}
			} );
		} );
		pairs.sort( function ( x, y ) {
			return y.days - x.days || x.gap - y.gap || ( x.t < y.t ? -1 : x.t > y.t ? 1 : x.b.i - y.b.i );
		} );
		pairs.forEach( function ( p ) {
			if ( p.b.got || ! want[ p.t ] ) { return; }
			p.b.time = p.t;
			p.b.got = want[ p.t ];
			delete want[ p.t ];
		} );

		var out = {};
		base.forEach( function ( b ) {
			if ( ! b.got ) { out[ b.line.rule_id ] = { suppress: true }; return; }
			var edit = {}, spec = collapse( b.got );
			if ( b.time !== b.line.time ) { edit.time = b.time; }
			if ( spec !== collapse( b.days ) ) { edit.day_spec = spec; }
			if ( edit.time || edit.day_spec ) { out[ b.line.rule_id ] = edit; }
		} );

		// 3. Whatever is still wanted is a new line, placed among the others by time.
		//    (Reaching here means no line was spare, so its neighbour is printed.)
		var placed = base.map( function ( b ) { return { id: b.line.rule_id, time: b.time }; } );
		Object.keys( want ).sort().forEach( function ( t ) {
			var before = placed[0];
			placed.forEach( function ( p ) {
				if ( p.time <= t && ( before.time > t || p.time >= before.time ) ) { before = p; }
			} );
			var like = calc[0], rid = id + t.replace( ':', '' );
			out[ rid ] = {
				rule_id: rid, section: like.section, label: like.label, kind: 'minyan',
				day_spec: collapse( want[ t ] ), date: null, time: t, qualifier: null,
				source: 'manual', after: before.id
			};
			placed.push( { id: rid, time: t } );
		} );
		return out;
	}

	return {
		DAYS: DAYS, expand: expand, collapse: collapse, isDayLine: isDayLine,
		byDay: byDay, rows: rows, plan: plan
	};
} ) );
