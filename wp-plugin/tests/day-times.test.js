// node --test wp-plugin/tests/day-times.test.js
'use strict';
const test = require( 'node:test' );
const assert = require( 'node:assert' );
const D = require( '../ttcc-zmanim/public/js/day-times.js' );

const line = ( rule_id, time, day_spec ) => ( { rule_id, time, day_spec, label: 'Shacharis', section: 'Weekday', kind: 'minyan' } );
const SHACHARIS = [
	line( 'shacharis_sun_1', '08:00', 'Sun.' ), line( 'shacharis_sun_2', '09:15', 'Sun.' ),
	line( 'shacharis_wk_1', '06:15', 'Mon.–Fri.' ), line( 'shacharis_wk_2', '07:30', 'Mon.–Fri.' )
];

/** What the engine does with the edits (rules.apply_overrides). */
function apply( calc, edits ) {
	const out = calc.filter( ( l ) => ! ( edits[ l.rule_id ] || {} ).suppress ).map( ( l ) => ( { ...l, ...edits[ l.rule_id ] } ) );
	for ( const [ id, e ] of Object.entries( edits ) ) {
		if ( ! id.startsWith( 'add:' ) ) { continue; }
		const at = out.findIndex( ( l ) => l.rule_id === e.after );
		assert.notStrictEqual( at, -1, 'an added line must follow a printed one' );
		out.splice( at + 1, 0, e );
	}
	return out;
}
const table = () => D.byDay( SHACHARIS, D.DAYS );
const plan = ( t ) => D.plan( SHACHARIS, t, 'add:day-Shacharis-' );

test( 'day ranges read and write the engine\'s wording', () => {
	for ( const s of [ 'Sun.', 'Mon.–Fri.', 'Sun. & Mon., Fri.', 'Mon., Wed.–Fri.', 'Tues. & Wed.' ] ) {
		assert.strictEqual( D.collapse( D.expand( s ) ), s );
	}
	assert.deepStrictEqual( D.expand( 'Shabbos' ), [] );
	assert.deepStrictEqual( D.expand( null ), [] );
} );

test( 'nothing changed means no edits', () => {
	assert.deepStrictEqual( plan( table() ), {} );
} );

test( 'one day earlier is one shortened line and one added', () => {
	const t = table();
	t[ 'Tues.' ] = [ '06:45', '07:30' ];
	const e = plan( t );
	assert.deepStrictEqual( Object.keys( e ), [ 'shacharis_wk_1', 'add:day-Shacharis-0645' ] );
	assert.deepStrictEqual( e.shacharis_wk_1, { day_spec: 'Mon., Wed.–Fri.' } );
} );

test( 'the whole week on Sunday times hides nothing it need not', () => {
	const t = table();
	D.DAYS.forEach( ( d ) => { t[ d ] = [ '08:00', '09:15' ]; } );
	assert.deepStrictEqual( plan( t ), {
		shacharis_sun_1: { day_spec: 'Sun.–Fri.' }, shacharis_sun_2: { day_spec: 'Sun.–Fri.' },
		shacharis_wk_1: { suppress: true }, shacharis_wk_2: { suppress: true }
	} );
} );

test( 'moving a time everywhere just moves the line', () => {
	const t = table();
	D.DAYS.slice( 1 ).forEach( ( d ) => { t[ d ] = [ '06:20', '07:30' ]; } );
	assert.deepStrictEqual( plan( t ), { shacharis_wk_1: { time: '06:20' } } );
} );

test( 'any week of times survives the round trip', () => {
	const pool = [ '06:00', '06:15', '06:45', '07:30', '08:00', '09:15', '10:00' ];
	let seed = 7;
	const rnd = ( n ) => ( seed = ( seed * 1103515245 + 12345 ) % 2147483648 ) % n;
	for ( let i = 0; i < 5000; i++ ) {
		const t = {};
		D.DAYS.forEach( ( d ) => {
			t[ d ] = rnd( 3 ) ? pool.filter( () => 0 === rnd( 3 ) ) : table()[ d ];
		} );
		const printed = apply( SHACHARIS, plan( t ) );
		assert.deepStrictEqual( D.byDay( printed, D.DAYS ), t );
	}
} );

test( 'rows group equal days and keep a split day apart', () => {
	assert.deepStrictEqual( D.rows( table() ).map( ( r ) => D.collapse( r.days ) ), [ 'Sun.', 'Mon.–Fri.' ] );
	assert.deepStrictEqual( D.rows( table(), [ 'Tues.' ] ).map( ( r ) => D.collapse( r.days ) ),
		[ 'Sun.', 'Mon., Wed.–Fri.', 'Tues.' ] );
} );
