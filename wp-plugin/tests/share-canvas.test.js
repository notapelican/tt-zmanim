// node --test wp-plugin/tests/share-canvas.test.js   (needs python3; run from anywhere)
'use strict';
const test = require( 'node:test' );
const assert = require( 'node:assert' );
const path = require( 'node:path' );
const { execFileSync } = require( 'node:child_process' );
const C = require( '../ttcc-zmanim/public/js/share-canvas.js' );

const service = ( name ) => execFileSync( 'python3',
	[ '-c', 'import sys; from service.raster import _canvas_css; print(_canvas_css(sys.argv[1]))', name ],
	{ cwd: path.join( __dirname, '../..' ), encoding: 'utf8' } );
const plain = ( css ) => css.replace( /<\/?style[^>]*>/g, '' ).replace( /\/\*[\s\S]*?\*\//g, '' ).replace( /\s+/g, '' );

for ( const name of [ 'square', 'portrait' ] ) {
	test( name + ' preview is laid out exactly as the service lays out the image', () => {
		assert.strictEqual( plain( C.css( name ) ), plain( service( name ) ) );
	} );
}

test( 'the canvas goes at the end of the head', () => {
	assert.match( C.apply( '<html><HEAD><title>x</title></HEAD><body></body></html>', 'square' ), /<\/title><style id="ttcc-canvas-square">[\s\S]*<\/style><\/HEAD>/ );
} );
