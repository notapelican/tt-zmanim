/**
 * The share-image canvases, as CSS over the sheet's own HTML.
 *
 * The service makes the WhatsApp (1:1) and tall (3:4) pictures by adding this
 * CSS to the sheet and photographing it. Adding the same CSS in the browser
 * shows the same picture at once, with no render to wait for.
 *
 * This is a copy of _canvas_css() in service/raster.py. The two must stay the
 * same or the preview stops matching what is sent:
 * wp-plugin/tests/share-canvas.test.js compares them.
 */
( function ( root, factory ) {
	if ( 'object' === typeof module && module.exports ) { module.exports = factory(); }
	else { root.TTCCShareCanvas = factory(); }
}( this, function () {
	'use strict';

	var A4 = [ 210 * 96 / 25.4, 297 * 96 / 25.4 ];
	var CANVAS = {
		square: { w: 1080, h: 1080, pad: 32, reflow: true, css: '' },
		portrait: { w: 1080, h: 1440, pad: 40, reflow: false, css: [
			'.single .row { margin:2.5px 0 !important; }',
			'.single .barwrap { margin:9px 0 3px !important; }',
			'.single .subtitle { margin-bottom:6px !important; }',
			'.single .foot { margin-top:12px !important; }',
			'.page-cells.two { grid-template-columns:1fr !important; }',
			'.page-cells.two > .cell { padding:0 0 2mm !important; }',
			'.page-cells.two > .cell:nth-child(2n) { border-left:0 !important; border-top:1px solid #000 !important; padding:2mm 0 0 !important; }'
		].join( '\n' ) }
	};

	function g( n ) { return String( parseFloat( n.toPrecision( 6 ) ) ); }

	function css( name ) {
		var c = CANVAS[ name ];
		var aw = c.w - 2 * c.pad, ah = c.h - 2 * c.pad;
		var pw = c.reflow ? aw : A4[0], ph = c.reflow ? ah : A4[1];
		var scale = c.reflow ? 1 : Math.min( aw / pw, ah / ph );
		return [
			':root { --ttcc-fit-max: 4; }',
			'html { margin:0 !important; padding:0 !important; background:#fff !important; }',
			'body, body.sheet { position:relative !important; margin:0 !important; width:' + c.w + 'px !important; height:' + c.h + 'px !important; overflow:hidden !important; background:#fff !important; }',
			'.page { position:absolute !important; left:50% !important; top:50% !important; width:' + g( pw ) + 'px !important; height:' + g( ph ) + 'px !important; margin:0 !important; box-shadow:none !important; transform:translate(-50%, -50%) scale(' + g( scale ) + ') !important; page-break-after:auto !important; break-after:auto !important; }',
			'.page ~ .page { display:none !important; }',
			c.css
		].join( '\n' );
	}

	/** The sheet's HTML, laid out as the named share image. */
	function apply( html, name ) {
		var at = html.toLowerCase().indexOf( '</head>' );
		var style = '<style id="ttcc-canvas-' + name + '">' + css( name ) + '</style>';
		return at < 0 ? style + html : html.slice( 0, at ) + style + html.slice( at );
	}

	return { SIZE: { square: [ 1080, 1080 ], portrait: [ 1080, 1440 ] }, css: css, apply: apply };
} ) );
