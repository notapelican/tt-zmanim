<?php
/**
 * Front-end ("clergy") timesheet generator: the [ttcc_generator] shortcode, the
 * public routes it calls, and its export handler.
 *
 * Deliberately narrower than the wp-admin dashboard. A clergy member picks a
 * week (or a run of weeks), optionally adjusts minyan times / adds lines and
 * notes, and exports a PDF, an image, or the WhatsApp broadcast text. Styling is
 * NOT exposed: every sheet is rendered with the site's house design (the default
 * style preset, else the Settings > Modern layout defaults), and the only choice
 * is Classic (the default) or Modern.
 *
 * Times stay the engine's. Like the admin dashboard, this class only forwards
 * line/note overrides to the service and never computes or re-rounds a time.
 *
 * Overrides saved in wp-admin for the same weeks are merged in UNDERNEATH the
 * visitor's own edits (both are block-scoped, so only the shown weeks apply), so
 * a front-end sheet reflects the corrections the shul already published.
 *
 * Trust model: the routes are reachable by any visitor who can see the page
 * (Settings > Clergy generator can require a login instead), so requests are
 * validated field by field, range-capped, throttled per IP, and stripped of any
 * design keys. Nothing here writes to the timesheet archive.
 *
 * Edits can be SAVED per week, for whoever opens that week here next. They live
 * in their own table (TTCC_Zmanim_Storage::week_edits_table) and are read only
 * by this page: because the page may be open to anyone, a save must never reach
 * the public week page, the screens or the archive by itself. Saves are sent as
 * per-line changes and merged, and each week keeps its earlier versions.
 *
 * @package TTCC_Zmanim
 */

defined( 'ABSPATH' ) || exit;

class TTCC_Zmanim_Generator {

	const SHORTCODE     = 'ttcc_generator';
	const EXPORT_ACTION = 'ttcc_gen_export';
	const EXPORT_NONCE  = 'ttcc_gen_export';

	/** Hard caps on what a front-end visitor may ask the engine for. */
	// 6 covers a whole Tishrei (Erev Rosh Hashana through Shabbos Bereishis).
	const MAX_WEEKS   = 6;
	const WINDOW_DAYS = 730;

	/** Rendered-sheet cache (unedited sheets only). */
	const CACHE_TTL = 30 * MINUTE_IN_SECONDS;

	/** Per-IP throttle: builds (preview / WhatsApp), file exports, and pictures
	 * made ready for a phone's share sheet. The page fetches the weeks around the
	 * one on screen ahead of time, so a build budget covers a few per visit; a
	 * build is engine work only, no browser. Sharing has its own budget so that
	 * opening the Send screen can never use up the download allowance. */
	const THROTTLE_WINDOW = 600;
	const THROTTLE_BUILD  = 300;
	const THROTTLE_EXPORT = 30;
	const THROTTLE_VIEW   = 60;
	const THROTTLE_SAVE   = 60;

	/** Override-payload caps (a normal sheet uses a handful of each). */
	const MAX_LINE_EDITS  = 200;

	/** Reserved override id carrying a week's school-holiday days. */
	const SCHOOL_HOLIDAYS_KEY = 'school_holidays';
	const SCHOOL_DAYS         = array( 'Mon.', 'Tues.', 'Wed.', 'Thurs.', 'Fri.' );
	const MAX_NOTE_BLOCKS = 60;
	const MAX_ADDED_NOTES = 12;

	// --- wiring ---------------------------------------------------------------

	public function hooks() {
		add_shortcode( self::SHORTCODE, array( __CLASS__, 'shortcode' ) );
		add_action( 'wp_enqueue_scripts', array( __CLASS__, 'register_assets' ) );
		add_action( 'wp_ajax_' . self::EXPORT_ACTION, array( __CLASS__, 'handle_export' ) );
		add_action( 'wp_ajax_nopriv_' . self::EXPORT_ACTION, array( __CLASS__, 'handle_export' ) );
	}

	public function register_routes() {
		$perm = array( __CLASS__, 'can_use' );

		register_rest_route( TTCC_Zmanim_REST::NS, '/generator/preview', array(
			'methods'             => 'POST',
			'callback'            => array( __CLASS__, 'rest_preview' ),
			'permission_callback' => $perm,
		) );

		register_rest_route( TTCC_Zmanim_REST::NS, '/generator/whatsapp', array(
			'methods'             => 'POST',
			'callback'            => array( __CLASS__, 'rest_whatsapp' ),
			'permission_callback' => $perm,
		) );

		register_rest_route( TTCC_Zmanim_REST::NS, '/generator/save', array(
			'methods'             => 'POST',
			'callback'            => array( __CLASS__, 'rest_save' ),
			'permission_callback' => $perm,
		) );

		// POST, not GET: a page cache must never answer these.
		register_rest_route( TTCC_Zmanim_REST::NS, '/generator/saved', array(
			'methods'             => 'POST',
			'callback'            => array( __CLASS__, 'rest_saved' ),
			'permission_callback' => $perm,
		) );

		register_rest_route( TTCC_Zmanim_REST::NS, '/generator/version', array(
			'methods'             => 'POST',
			'callback'            => array( __CLASS__, 'rest_version' ),
			'permission_callback' => $perm,
		) );
	}

	// --- access ---------------------------------------------------------------

	/**
	 * Who may generate from the front end. 'open' (default) = anyone who can see
	 * the page; 'logged_in' = signed-in users; 'off' = nobody but timesheet
	 * managers (so an admin can still preview the page).
	 */
	public static function can_use() {
		if ( current_user_can( TTCC_ZMANIM_CAP ) ) {
			return true;
		}
		$mode = TTCC_Zmanim_Settings::generator_access();
		if ( 'off' === $mode ) {
			return false;
		}
		if ( 'logged_in' === $mode ) {
			return is_user_logged_in();
		}
		return true;
	}

	public static function register_assets() {
		wp_register_style(
			'ttcc-generator-fonts',
			'https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400..700&display=swap',
			array(),
			null // phpcs:ignore WordPress.WP.EnqueuedResourceParameters.MissingVersion -- Google Fonts URL is versioned by its query args.
		);
		wp_register_style( 'ttcc-generator', TTCC_ZMANIM_URL . 'public/css/generator.css', array( 'ttcc-generator-fonts' ), TTCC_ZMANIM_VERSION );
		wp_register_script( 'ttcc-day-times', TTCC_ZMANIM_URL . 'public/js/day-times.js', array(), TTCC_ZMANIM_VERSION, true );
		wp_register_script( 'ttcc-share-canvas', TTCC_ZMANIM_URL . 'public/js/share-canvas.js', array(), TTCC_ZMANIM_VERSION, true );
		wp_register_script( 'ttcc-generator', TTCC_ZMANIM_URL . 'public/js/generator.js', array( 'ttcc-day-times', 'ttcc-share-canvas' ), TTCC_ZMANIM_VERSION, true );
	}

	// --- shortcode ------------------------------------------------------------

	/**
	 * [ttcc_generator] — the generator UI.
	 *
	 * Attributes: title (its name for screen readers), footer, weeks (initial 1..MAX_WEEKS),
	 * style (classic|modern initial choice).
	 */
	public static function shortcode( $atts ) {
		$atts = shortcode_atts(
			array(
				'title'   => __( 'Timesheet generator', 'ttcc-zmanim' ),
				'footer'  => __( "Times are calculated by the TTCC zmanim engine according to the Alter Rebbe's zmanim. Check the sheet before it is published.", 'ttcc-zmanim' ),
				'weeks'   => '1',
				'style'   => 'classic',
			),
			$atts,
			self::SHORTCODE
		);

		if ( ! self::can_use() ) {
			return '<div class="ttcc-gen-notice">' . esc_html__( 'The timesheet generator is available to signed-in shul staff.', 'ttcc-zmanim' ) . '</div>';
		}

		wp_enqueue_style( 'ttcc-generator' );
		wp_enqueue_script( 'ttcc-generator' );

		$uid   = 'ttcc-gen-' . wp_unique_id();
		$weeks = max( 1, min( self::MAX_WEEKS, (int) $atts['weeks'] ) );
		$cfg   = array(
			'id'           => $uid,
			'restUrl'      => esc_url_raw( rest_url( TTCC_Zmanim_REST::NS . '/generator' ) ),
			'ajaxUrl'      => esc_url_raw( admin_url( 'admin-ajax.php' ) ),
			'exportAction' => self::EXPORT_ACTION,
			// Nonces are only useful for signed-in visitors: an anonymous page view
			// may be served from a page cache with a stale nonce, and WordPress
			// rejects a REST request that carries an invalid one. These routes are
			// public and read-only, so anonymous callers simply send no nonce.
			'nonce'        => is_user_logged_in() ? wp_create_nonce( 'wp_rest' ) : '',
			'exportNonce'  => is_user_logged_in() ? wp_create_nonce( self::EXPORT_NONCE ) : '',
			'sunday'       => TTCC_Zmanim_Public::current_sunday(),
			'weeks'        => $weeks,
			'template'     => 'modern' === $atts['style'] ? 'modern' : 'classic',
			'i18n'         => self::i18n(),
		);

		ob_start();
		?>
<div class="ttcc-gen" id="<?php echo esc_attr( $uid ); ?>" data-screen="home">
	<div class="tg-card">
		<div class="tg-body">
		<div class="tg-panel">

			<p class="tg-alert" data-role="alert" role="alert" hidden></p>

			<section class="tg-home" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
				<div class="tg-weekbar">
					<button type="button" class="tg-icon-btn" data-nav="-1" aria-label="<?php esc_attr_e( 'Previous week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M13.5 4.5 7 11l6.5 6.5"></path></svg></button>
					<span class="tg-datepick">
						<span data-role="dates" aria-hidden="true"></span>
						<input type="date" data-role="start" aria-label="<?php esc_attr_e( 'Starting (any day, runs to Shabbos)', 'ttcc-zmanim' ); ?>" />
					</span>
					<button type="button" class="tg-icon-btn" data-nav="1" aria-label="<?php esc_attr_e( 'Next week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M8.5 4.5 15 11l-6.5 6.5"></path></svg></button>
				</div>
				<h2 class="tg-title" data-role="title" aria-live="polite"></h2>
				<div class="tg-h-row">
					<h3 class="tg-h"><?php esc_html_e( 'Different this week', 'ttcc-zmanim' ); ?></h3>
					<button type="button" class="tg-text-btn" data-role="today" hidden><?php esc_html_e( 'Back to today', 'ttcc-zmanim' ); ?></button>
				</div>
				<dl class="tg-diff" data-role="diff"></dl>

				<?php // The main button deals with whatever the preview is showing: copy an image, download the PDF. ?>
				<div class="tg-go">
					<button type="button" class="tg-big" data-role="send-shown"><span data-role="send-label"></span> <svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M8 8h11v11H8zM14 8V3H3v11h5"></path></svg></button>
					<div class="tg-pair tg-narrow">
						<button type="button" class="tg-line-btn" data-go="send"><?php esc_html_e( 'Other ways to send', 'ttcc-zmanim' ); ?></button>
						<button type="button" class="tg-line-btn" data-go="change"><?php esc_html_e( 'Change a time', 'ttcc-zmanim' ); ?></button>
						<button type="button" class="tg-line-btn tg-full" data-go="setup"><?php esc_html_e( 'Set up sheet', 'ttcc-zmanim' ); ?></button>
					</div>
					<div class="tg-three tg-wide">
						<button type="button" class="tg-line-btn tg-image-only" data-role="get-shown"><?php esc_html_e( 'Download', 'ttcc-zmanim' ); ?></button>
						<button type="button" class="tg-line-btn" data-go="text"><?php esc_html_e( 'Text', 'ttcc-zmanim' ); ?></button>
						<button type="button" class="tg-line-btn tg-image-only" data-export="pdf"><?php esc_html_e( 'PDF', 'ttcc-zmanim' ); ?></button>
						<button type="button" class="tg-line-btn tg-image-only tg-if-share" data-role="share-shown"><?php esc_html_e( 'Share', 'ttcc-zmanim' ); ?></button>
					</div>
				</div>
			</section>

			<section class="tg-setup" aria-label="<?php esc_attr_e( 'Set up sheet', 'ttcc-zmanim' ); ?>">
				<header class="tg-bar tg-narrow"><h3><?php esc_html_e( 'Set up sheet', 'ttcc-zmanim' ); ?></h3><button type="button" class="tg-icon-btn" data-go="home" aria-label="<?php esc_attr_e( 'Back to the week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M5 5l12 12M17 5L5 17"></path></svg></button></header>
				<div class="tg-setup-change">
				<h3 class="tg-h"><?php esc_html_e( 'Change it', 'ttcc-zmanim' ); ?></h3>
				<div class="tg-wrap">
					<button type="button" class="tg-line-btn tg-wide" data-go="change"><?php esc_html_e( 'Change a time', 'ttcc-zmanim' ); ?></button>
					<button type="button" class="tg-line-btn" data-add="|+line"><?php esc_html_e( 'Add a line', 'ttcc-zmanim' ); ?></button>
					<button type="button" class="tg-line-btn" data-add="|+notes"><?php esc_html_e( 'Notes', 'ttcc-zmanim' ); ?></button>
					<button type="button" class="tg-line-btn tg-saved-btn" data-go="saved"><?php esc_html_e( 'Saved weeks', 'ttcc-zmanim' ); ?></button>
				</div>
				</div>
				<div>
				<h3 class="tg-h tg-wide"><?php esc_html_e( 'This sheet', 'ttcc-zmanim' ); ?></h3>
				<div class="tg-sets-grid">
					<label class="tg-set-row"><span><?php esc_html_e( 'Weeks', 'ttcc-zmanim' ); ?></span>
						<select data-set="weeks">
							<?php for ( $i = 1; $i <= self::MAX_WEEKS; $i++ ) : ?>
								<option value="<?php echo esc_attr( $i ); ?>"><?php echo esc_html( $i ); ?></option>
							<?php endfor; ?>
						</select></label>
					<label class="tg-set-row"><span><?php esc_html_e( 'Minyanim', 'ttcc-zmanim' ); ?></span>
						<select data-role="schedule">
							<option value="regular"><?php esc_html_e( 'Regular', 'ttcc-zmanim' ); ?></option>
							<option value="holiday"><?php esc_html_e( 'Holiday', 'ttcc-zmanim' ); ?></option>
							<option value="some"><?php esc_html_e( 'Holiday some days', 'ttcc-zmanim' ); ?></option>
						</select></label>
					<label class="tg-set-row"><span><?php esc_html_e( 'Pages', 'ttcc-zmanim' ); ?></span>
						<select data-set="layout">
							<option value=""><?php esc_html_e( 'Weekly', 'ttcc-zmanim' ); ?></option>
							<option value="flow"><?php esc_html_e( 'One page', 'ttcc-zmanim' ); ?></option>
						</select></label>
					<label class="tg-set-row"><span><?php esc_html_e( 'Style', 'ttcc-zmanim' ); ?></span>
						<select data-set="template">
							<option value="classic"><?php esc_html_e( 'Classic', 'ttcc-zmanim' ); ?></option>
							<option value="modern"><?php esc_html_e( 'Modern', 'ttcc-zmanim' ); ?></option>
						</select></label>
				</div>
				<p class="tg-hint"><?php esc_html_e( 'Holiday adds the 9:15am Shacharis, Mon. to Fri. One page puts everything on a single sheet, as for Tishrei, in the Classic style.', 'ttcc-zmanim' ); ?></p>
				</div>
			</section>

			<section class="tg-send">
				<header class="tg-bar"><h3 data-name="<?php esc_attr_e( 'Send %s as', 'ttcc-zmanim' ); ?>"></h3><button type="button" class="tg-icon-btn" data-go="home" aria-label="<?php esc_attr_e( 'Back to the week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M5 5l12 12M17 5L5 17"></path></svg></button></header>
				<div class="tg-band is-navy">
					<div class="tg-band-text">
						<button type="button" class="tg-band-main" data-copy="portrait"><?php esc_html_e( 'Tall image', 'ttcc-zmanim' ); ?></button>
						<p><?php esc_html_e( 'Tap to copy', 'ttcc-zmanim' ); ?></p>
						<div class="tg-band-more">
							<button type="button" class="tg-text-btn" data-export="png" data-variant="portrait"><?php esc_html_e( 'Download', 'ttcc-zmanim' ); ?></button>
							<button type="button" class="tg-text-btn tg-if-share" data-share="portrait"><?php esc_html_e( 'Share', 'ttcc-zmanim' ); ?></button>
						</div>
						<p class="tg-hint" data-role="pages-note" hidden></p>
					</div>
					<span class="tg-mini-sheet" data-mini="portrait"></span>
				</div>
				<div class="tg-band is-amber">
					<div class="tg-band-text">
						<button type="button" class="tg-band-main" data-go="text"><?php esc_html_e( 'WhatsApp text', 'ttcc-zmanim' ); ?></button>
						<p><?php esc_html_e( 'Copy it, or open in WhatsApp', 'ttcc-zmanim' ); ?></p>
					</div>
					<span class="tg-wa-mini" data-role="wa-mini" aria-hidden="true"></span>
				</div>
				<div class="tg-band is-sky">
					<div class="tg-band-text">
						<button type="button" class="tg-band-main" data-copy="square"><?php esc_html_e( 'Square image', 'ttcc-zmanim' ); ?></button>
						<p><?php esc_html_e( 'Tap to copy. A chat shows it whole.', 'ttcc-zmanim' ); ?></p>
						<div class="tg-band-more">
							<button type="button" class="tg-text-btn" data-export="png" data-variant="square"><?php esc_html_e( 'Download', 'ttcc-zmanim' ); ?></button>
							<button type="button" class="tg-text-btn tg-if-share" data-share="square"><?php esc_html_e( 'Share', 'ttcc-zmanim' ); ?></button>
						</div>
					</div>
					<span class="tg-mini-sheet" data-mini="square"></span>
				</div>
				<div class="tg-band is-white">
					<div class="tg-band-text">
						<button type="button" class="tg-band-main" data-export="pdf"><?php esc_html_e( 'PDF', 'ttcc-zmanim' ); ?></button>
						<p><?php esc_html_e( 'A4, to print or email', 'ttcc-zmanim' ); ?></p>
					</div>
					<span class="tg-mini-sheet" data-mini="sheet"></span>
				</div>
			</section>

			<section class="tg-text" aria-label="<?php esc_attr_e( 'WhatsApp text', 'ttcc-zmanim' ); ?>">
				<header class="tg-bar"><h3><?php esc_html_e( 'WhatsApp text', 'ttcc-zmanim' ); ?></h3><button type="button" class="tg-icon-btn" data-go="home" aria-label="<?php esc_attr_e( 'Back to the week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M5 5l12 12M17 5L5 17"></path></svg></button></header>
				<div class="tg-text-in">
					<textarea data-role="wa-text" rows="14" spellcheck="false" aria-label="<?php esc_attr_e( 'The message, which you can edit before copying', 'ttcc-zmanim' ); ?>"></textarea>
					<p class="tg-hint"><?php esc_html_e( 'Essential minyan times only. The *asterisks* become bold in WhatsApp.', 'ttcc-zmanim' ); ?></p>
					<div class="tg-pair">
						<button type="button" class="tg-solid-btn" data-role="wa-copy"><?php esc_html_e( 'Copy text', 'ttcc-zmanim' ); ?></button>
						<a class="tg-line-btn" data-role="wa-open" href="#" target="_blank" rel="noopener noreferrer" hidden><?php esc_html_e( 'Open in WhatsApp', 'ttcc-zmanim' ); ?></a>
					</div>
					<p class="tg-hint" data-role="wa-status" role="status" aria-live="polite"></p>
				</div>
			</section>

			<section class="tg-change" aria-label="<?php esc_attr_e( 'Change a time', 'ttcc-zmanim' ); ?>">
				<header class="tg-bar"><h3><?php esc_html_e( 'What\'s changing?', 'ttcc-zmanim' ); ?></h3><button type="button" class="tg-icon-btn" data-go="home" aria-label="<?php esc_attr_e( 'Back to the week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M5 5l12 12M17 5L5 17"></path></svg></button></header>
				<nav class="tg-jump" data-role="jump" aria-label="<?php esc_attr_e( 'Weeks and days on this sheet', 'ttcc-zmanim' ); ?>" hidden></nav>
				<div data-role="editor-body"></div>
				<p class="tg-hint"><?php esc_html_e( 'Astronomical times are calculated and cannot be changed. Saved changes show for whoever opens this week here next, not on the website or the screens.', 'ttcc-zmanim' ); ?></p>
				<button type="button" class="tg-line-btn tg-reset" data-role="reset" hidden><?php esc_html_e( 'Put everything back to calculated', 'ttcc-zmanim' ); ?></button>
			</section>

			<section class="tg-saved" aria-label="<?php esc_attr_e( 'Saved weeks', 'ttcc-zmanim' ); ?>">
				<header class="tg-bar"><h3><?php esc_html_e( 'Saved weeks', 'ttcc-zmanim' ); ?></h3><button type="button" class="tg-icon-btn" data-go="home" aria-label="<?php esc_attr_e( 'Back to the week', 'ttcc-zmanim' ); ?>"><svg class="tg-ic" viewBox="0 0 22 22" aria-hidden="true" focusable="false"><path d="M5 5l12 12M17 5L5 17"></path></svg></button></header>
				<div class="tg-saved-list" data-role="saved-list"></div>
			</section>

			<div class="tg-savebar" data-role="savebar" hidden>
				<span class="tg-sr" data-role="save-state" role="status" aria-live="polite"></span>
				<button type="button" class="tg-line-btn" data-role="discard"><?php esc_html_e( 'Discard', 'ttcc-zmanim' ); ?></button>
				<button type="button" class="tg-solid-btn" data-role="save"></button>
			</div>
		</div><!-- /.tg-panel -->

		<div class="tg-pane"><div class="tg-pane-in">
			<div class="tg-pane-bar">
				<div class="tg-seg" role="group" aria-label="<?php esc_attr_e( 'What to preview', 'ttcc-zmanim' ); ?>">
					<?php // Default view: the tall 3:4 share image (see DEFAULT_VIEW in public/js/generator.js). ?>
					<button type="button" data-view="portrait" aria-pressed="true"><?php esc_html_e( 'Tall', 'ttcc-zmanim' ); ?></button>
					<button type="button" data-view="square" aria-pressed="false"><?php esc_html_e( 'Square', 'ttcc-zmanim' ); ?></button>
					<button type="button" data-view="sheet" aria-pressed="false"><?php esc_html_e( 'A4', 'ttcc-zmanim' ); ?></button>
				</div>
				<div class="tg-zoom">
					<button type="button" class="tg-zoom-btn" data-zoom="-" aria-label="<?php esc_attr_e( 'Zoom out', 'ttcc-zmanim' ); ?>">&minus;</button>
					<button type="button" class="tg-zoom-btn tg-zoom-fit" data-zoom="fit" aria-label="<?php esc_attr_e( 'Fit the sheet to the screen', 'ttcc-zmanim' ); ?>"><span data-role="zoom-val">100%</span></button>
					<button type="button" class="tg-zoom-btn" data-zoom="+" aria-label="<?php esc_attr_e( 'Zoom in', 'ttcc-zmanim' ); ?>">+</button>
				</div>
			</div>
			<p class="tg-hint" data-role="pages-note" hidden></p>
			<p class="tg-hint"><?php esc_html_e( 'Tap a time on the sheet to change it.', 'ttcc-zmanim' ); ?></p>
			<div class="tg-frame-scroll">
				<div class="tg-frame" data-role="frame">
					<iframe class="tg-preview" data-role="preview" title="<?php esc_attr_e( 'Timesheet preview', 'ttcc-zmanim' ); ?>"></iframe>
				</div>
			</div>
		</div></div>

		<aside class="tg-weeks" aria-label="<?php esc_attr_e( 'Other weeks', 'ttcc-zmanim' ); ?>">
			<h3 class="tg-h"><?php esc_html_e( 'Other weeks', 'ttcc-zmanim' ); ?></h3>
			<div class="tg-weeks-list" data-role="weeks-list"></div>
			<button type="button" class="tg-line-btn" data-go="saved"><?php esc_html_e( 'Saved weeks', 'ttcc-zmanim' ); ?></button>
		</aside>
		</div>

		<footer class="tg-foot"><?php echo esc_html( $atts['footer'] ); ?> <span data-role="engine"></span></footer>
	</div>
	<div class="tg-toast" data-role="status" role="status" aria-live="polite"></div>
</div>
<script type="application/json" class="ttcc-gen-config"><?php
	echo wp_json_encode( $cfg, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- JSON_HEX_TAG-encoded.
?></script>
		<?php
		return ob_get_clean();
	}

	/** Strings the front-end script needs (it renders the editor client-side). */
	private static function i18n() {
		return array(
			'working'               => __( 'Working…', 'ttcc-zmanim' ),
			'building'              => __( 'Building the sheet…', 'ttcc-zmanim' ),
			'buildingText'          => __( 'Building the message…', 'ttcc-zmanim' ),
			'buildingImage'         => __( 'Rendering the image…', 'ttcc-zmanim' ),
			'imageFailed'           => __( 'The image could not be rendered.', 'ttcc-zmanim' ),
			'preparing'             => __( 'Preparing your download…', 'ttcc-zmanim' ),
			'previewFailed'         => __( 'The sheet could not be built.', 'ttcc-zmanim' ),
			'textFailed'            => __( 'The message could not be built.', 'ttcc-zmanim' ),
			'throttled'             => __( 'Too many sheets in a short time — please wait a minute and try again.', 'ttcc-zmanim' ),
			/* translators: %d: how many printed sheets (pages) the range needs. */
			'squarePartial'         => __( 'This range fills %d sheets. The images show the first; the PDF has them all.', 'ttcc-zmanim' ),
			'nothingToEdit'         => __( 'Nothing to edit for this range yet.', 'ttcc-zmanim' ),
			'notes'                 => __( 'Notes', 'ttcc-zmanim' ),
			'noteText'              => __( 'Note text', 'ttcc-zmanim' ),
			'addNote'               => __( 'Add a note', 'ttcc-zmanim' ),
			'removeNote'            => __( 'Remove this note', 'ttcc-zmanim' ),
			'addLine'               => __( 'Add a line', 'ttcc-zmanim' ),
			'add'                   => __( 'Add', 'ttcc-zmanim' ),
			'cancel'                => __( 'Cancel', 'ttcc-zmanim' ),
			'removeLine'            => __( 'Hide this line', 'ttcc-zmanim' ),
			'restoreLine'           => __( 'Restore', 'ttcc-zmanim' ),
			'hiddenLines'           => __( 'Hidden lines', 'ttcc-zmanim' ),
			'deleteLine'            => __( 'Delete this line', 'ttcc-zmanim' ),
			'revert'                => __( 'Back to calculated', 'ttcc-zmanim' ),
			'time'                  => __( 'Time', 'ttcc-zmanim' ),
			'noTime'                => __( ' No time', 'ttcc-zmanim' ),
			'section'               => __( 'Section', 'ttcc-zmanim' ),
			'newSection'            => __( 'New section…', 'ttcc-zmanim' ),
			'newSectionPlaceholder' => __( 'New section heading', 'ttcc-zmanim' ),
			'labelPlaceholder'      => __( 'Label — e.g. Special Mincha', 'ttcc-zmanim' ),
			'daysPlaceholder'       => __( 'Days (optional) — e.g. Wed.', 'ttcc-zmanim' ),
			'position'              => __( 'Where it goes', 'ttcc-zmanim' ),
			'atSectionEnd'          => __( 'At the end of the section', 'ttcc-zmanim' ),
			'after'                 => __( 'After:', 'ttcc-zmanim' ),
			'schoolHolidays'        => __( 'School holidays', 'ttcc-zmanim' ),
			'schoolAll'             => __( 'All week', 'ttcc-zmanim' ),
			'schoolNone'            => __( 'None', 'ttcc-zmanim' ),
			'schoolHint'            => __( 'Adds the 9:15am Shacharis on the days you pick. Tap a day to switch it.', 'ttcc-zmanim' ),
			'tagAdjusted'           => __( 'changed', 'ttcc-zmanim' ),
			'tagAdded'              => __( 'added', 'ttcc-zmanim' ),
			'copied'                => __( 'Copied!', 'ttcc-zmanim' ),
			'confirmReset'          => __( 'Put every line on this sheet back to its calculated time?', 'ttcc-zmanim' ),
			'confirmDiscard'        => __( 'Discard the changes you have not saved?', 'ttcc-zmanim' ),
			'saving'                => __( 'Saving…', 'ttcc-zmanim' ),
			'saveFailed'            => __( 'Your changes were not saved.', 'ttcc-zmanim' ),
			'unsaved'               => __( 'Changes not saved yet.', 'ttcc-zmanim' ),
			/* translators: %s: date and time. */
			'savedAt'               => __( 'Saved %s', 'ttcc-zmanim' ),
			/* translators: %s: person's name. */
			'savedBy'               => __( 'by %s', 'ttcc-zmanim' ),
			'versions'              => __( 'Earlier versions…', 'ttcc-zmanim' ),
			'versionLoaded'         => __( 'Earlier version loaded. Save to keep it.', 'ttcc-zmanim' ),
			'versionFailed'         => __( 'That version could not be opened.', 'ttcc-zmanim' ),
			'noSaved'               => __( 'No week has saved changes yet.', 'ttcc-zmanim' ),
			/* translators: %d: number of changes. */
			'changeCount'           => __( 'changes: %d', 'ttcc-zmanim' ),
			'addTime'               => __( 'Add a time', 'ttcc-zmanim' ),
			'removeTime'            => __( 'Remove this time', 'ttcc-zmanim' ),
			'noMinyan'              => __( 'No minyan', 'ttcc-zmanim' ),
			'to'                    => __( 'to', 'ttcc-zmanim' ),
			'note'                  => __( 'Note', 'ttcc-zmanim' ),
			'shabbos'               => __( 'Shabbos', 'ttcc-zmanim' ),
			'byHand'                => __( 'By hand', 'ttcc-zmanim' ),
			'regularWeek'           => __( 'Nothing. A regular week.', 'ttcc-zmanim' ),
			/* translators: %d: how many more differences there are. */
			'moreDiff'              => __( 'And %d more, on the sheet.', 'ttcc-zmanim' ),
			'schoolDiff'            => __( 'School holidays. 9:15am Shacharis added.', 'ttcc-zmanim' ),
			'saveChanges'           => __( 'Save changes', 'ttcc-zmanim' ),
			/* translators: %s: "Saved 27 Dec, 14:05 by Name". */
			'changedSaved'          => __( 'Changed. %s.', 'ttcc-zmanim' ),
			'savedNow'              => __( 'Saved', 'ttcc-zmanim' ),
			'typeTime'              => __( 'Press to type a time.', 'ttcc-zmanim' ),
			/* translators: %d: number of minutes. */
			'earlier'               => __( '%d minutes earlier', 'ttcc-zmanim' ),
			/* translators: %d: number of minutes. */
			'later'                 => __( '%d minutes later', 'ttcc-zmanim' ),
			'allDays'               => __( 'All days', 'ttcc-zmanim' ),
			'mixedDays'             => __( 'These days differ now. A change here sets them all.', 'ttcc-zmanim' ),
			'rest'                  => __( 'The rest of the sheet', 'ttcc-zmanim' ),
			/* translators: %s: the calculated time. */
			'backTo'                => __( 'Back to %s', 'ttcc-zmanim' ),
			'copyPortrait'          => __( 'Copy tall image', 'ttcc-zmanim' ),
			'copySquare'            => __( 'Copy square image', 'ttcc-zmanim' ),
			'getPortrait'           => __( 'Download tall image', 'ttcc-zmanim' ),
			'getSquare'             => __( 'Download square image', 'ttcc-zmanim' ),
			'getSheet'              => __( 'Download PDF', 'ttcc-zmanim' ),
			'copying'               => __( 'Copying the image…', 'ttcc-zmanim' ),
			'imageCopied'           => __( 'Image copied. Paste it into WhatsApp.', 'ttcc-zmanim' ),
			'cannotCopy'            => __( 'This browser would not copy the image, so it is downloading instead.', 'ttcc-zmanim' ),
			'tapAgain'              => __( 'Ready. Tap once more to send it.', 'ttcc-zmanim' ),
			/* translators: %1$s: zman name, %2$s: its time. */
			'earlierThan'           => __( 'Earlier than %1$s (%2$s). Allowed, but please check.', 'ttcc-zmanim' ),
			/* translators: %1$s: zman name, %2$s: its time. */
			'laterThan'             => __( 'Later than %1$s (%2$s). Allowed, but please check.', 'ttcc-zmanim' ),
		);
	}

	// --- REST callbacks -------------------------------------------------------

	public static function rest_preview( WP_REST_Request $req ) {
		$range = self::resolve_range( $req->get_param( 'start' ), $req->get_param( 'weeks' ) );
		if ( is_wp_error( $range ) ) {
			return $range;
		}
		$merged = self::with_saved( $range, self::sanitize_overrides( $req->get_param( 'overrides' ) ), $req->get_param( 'known' ) );
		$result = self::preview(
			$range,
			self::sanitize_template( $req->get_param( 'template' ) ),
			$merged,
			self::sanitize_layout( $req->get_param( 'layout' ) )
		);
		if ( is_wp_error( $result ) ) {
			return $result;
		}
		// Outside the cached payload: who saved what, for the weeks the page has
		// not loaded yet (a week with nothing saved is reported too, as null).
		$result['saved'] = (object) $merged['loaded'];
		return rest_ensure_response( $result );
	}

	public static function rest_whatsapp( WP_REST_Request $req ) {
		$range = self::resolve_range( $req->get_param( 'start' ), $req->get_param( 'weeks' ) );
		if ( is_wp_error( $range ) ) {
			return $range;
		}
		$overrides = self::with_saved( $range, self::sanitize_overrides( $req->get_param( 'overrides' ) ), $req->get_param( 'known' ) );
		$cache_key = self::cache_key( 'wa', $range, $overrides );
		if ( $cache_key ) {
			$hit = get_transient( $cache_key );
			if ( is_array( $hit ) ) {
				return rest_ensure_response( $hit );
			}
		}

		$throttled = self::throttle( 'build', self::THROTTLE_BUILD );
		if ( is_wp_error( $throttled ) ) {
			return $throttled;
		}
		$built = self::build_doc( $range, $overrides );
		if ( is_wp_error( $built ) ) {
			return self::as_error( $built );
		}
		$res = TTCC_Zmanim_Service_Client::whatsapp_text( $built['doc'] );
		if ( is_wp_error( $res ) ) {
			return self::as_error( $res );
		}
		$payload = array( 'text' => isset( $res['text'] ) ? (string) $res['text'] : '' );
		if ( $cache_key ) {
			set_transient( $cache_key, $payload, self::CACHE_TTL );
		}
		return rest_ensure_response( $payload );
	}

	/**
	 * Build + render for the preview pane. Returns {html, doc, engine_version}.
	 * Unedited sheets, and sheets exactly as they were saved, are served from
	 * (and stored in) a short-lived cache so browsing weeks costs the service
	 * nothing.
	 */
	private static function preview( $range, $template, $overrides, $layout = '' ) {
		$design = self::house_design( $template );
		// The design is part of the bucket, so editing the house style (or the
		// default preset) shows up on the next page load.
		$cache_key = self::cache_key( 'preview:' . $template . ':' . $layout . ':' . md5( (string) wp_json_encode( $design ) ), $range, $overrides );
		if ( $cache_key ) {
			$hit = get_transient( $cache_key );
			if ( is_array( $hit ) ) {
				return $hit;
			}
		}

		$throttled = self::throttle( 'build', self::THROTTLE_BUILD );
		if ( is_wp_error( $throttled ) ) {
			return $throttled;
		}
		$built = self::build_doc( $range, $overrides );
		if ( is_wp_error( $built ) ) {
			return self::as_error( $built );
		}
		$html = TTCC_Zmanim_Service_Client::render_html_doc( $built['doc'], 'print', $design, $layout );
		if ( is_wp_error( $html ) ) {
			return self::as_error( $html );
		}
		$payload = array(
			'html'           => $html['html'],
			'doc'            => $built['doc'],
			'notes_base'     => (object) $built['notes_base'],
			'engine_version' => $built['engine_version'],
		);
		if ( $cache_key ) {
			set_transient( $cache_key, $payload, self::CACHE_TTL );
		}
		return $payload;
	}

	// --- export ---------------------------------------------------------------

	/**
	 * admin-ajax (POST, front-end): stream a PDF/PNG of the visitor's sheet.
	 * POST fields: kind, variant (png only), start, weeks, template, overrides (JSON).
	 */
	public static function handle_export() {
		if ( ! self::can_use() ) {
			wp_die( esc_html__( 'The timesheet generator is not available.', 'ttcc-zmanim' ), '', array( 'response' => 403 ) );
		}
		// A signed-in visitor always has a fresh nonce, so verify theirs. Anonymous
		// visitors may hold a page-cached form, and this endpoint only re-renders
		// public timesheet data (no state change, nothing privileged), so a missing
		// nonce is not a security boundary there — the throttle bounds the cost.
		if ( is_user_logged_in() ) {
			$nonce = isset( $_POST['_wpnonce'] ) ? sanitize_text_field( wp_unslash( $_POST['_wpnonce'] ) ) : '';
			if ( ! wp_verify_nonce( $nonce, self::EXPORT_NONCE ) ) {
				wp_die( esc_html__( 'This page has expired — please reload it and try again.', 'ttcc-zmanim' ), '', array( 'response' => 403 ) );
			}
		}

		$kind = isset( $_POST['kind'] ) ? sanitize_key( wp_unslash( $_POST['kind'] ) ) : 'pdf';
		if ( ! in_array( $kind, array( 'pdf', 'png' ), true ) ) {
			wp_die( esc_html__( 'Unknown export type.', 'ttcc-zmanim' ), '', array( 'response' => 400 ) );
		}
		// Images come in two share shapes: 'square' (1:1, WhatsApp) and 'portrait'
		// (3:4, social). The PDF is always the print variant.
		$variant = 'print';
		if ( 'png' === $kind ) {
			$asked   = isset( $_POST['variant'] ) ? sanitize_key( wp_unslash( $_POST['variant'] ) ) : '';
			$variant = in_array( $asked, array( 'square', 'portrait' ), true ) ? $asked : 'square';
		}

		$range = self::resolve_range(
			isset( $_POST['start'] ) ? wp_unslash( $_POST['start'] ) : '', // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- validated in resolve_range().
			isset( $_POST['weeks'] ) ? wp_unslash( $_POST['weeks'] ) : 1  // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- cast to int in resolve_range().
		);
		if ( is_wp_error( $range ) ) {
			wp_die( esc_html( $range->get_error_message() ), '', array( 'response' => 400 ) );
		}

		$template  = self::sanitize_template( isset( $_POST['template'] ) ? wp_unslash( $_POST['template'] ) : '' ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- whitelisted in sanitize_template().
		$layout    = self::sanitize_layout( isset( $_POST['layout'] ) ? sanitize_key( wp_unslash( $_POST['layout'] ) ) : '' );
		$decoded   = isset( $_POST['overrides'] ) ? json_decode( wp_unslash( $_POST['overrides'] ), true ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- sanitized field-by-field below.
		$known     = isset( $_POST['known'] ) ? json_decode( wp_unslash( $_POST['known'] ), true ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- compared against computed dates in with_saved().
		$overrides = self::with_saved( $range, self::sanitize_overrides( $decoded ), $known );

		// An inline request is the page getting the picture ready for the phone's
		// share sheet rather than the visitor downloading it: same render, its own
		// budget, and handed over rather than offered as a file.
		$inline    = ! empty( $_POST['inline'] );
		$throttled = $inline
			? self::throttle( 'view', self::THROTTLE_VIEW )
			: self::throttle( 'export', self::THROTTLE_EXPORT );
		if ( is_wp_error( $throttled ) ) {
			wp_die( esc_html( $throttled->get_error_message() ), '', array( 'response' => 429 ) );
		}

		$built = self::build_doc( $range, $overrides );
		if ( is_wp_error( $built ) ) {
			wp_die( esc_html( $built->get_error_message() ), '', array( 'response' => 503 ) );
		}
		$result = TTCC_Zmanim_Service_Client::render_binary( $kind, $built['doc'], $variant, self::house_design( $template ), $layout );
		if ( is_wp_error( $result ) ) {
			wp_die( esc_html( $result->get_error_message() ), '', array( 'response' => 503 ) );
		}

		$suffix   = ( 'png' === $kind ) ? '-' . $variant : '';
		$filename = 'ttcc-times-' . $range['start'] . $suffix . '.' . $kind;
		nocache_headers();
		header( 'Content-Type: ' . ( $result['content_type'] ? $result['content_type'] : 'application/octet-stream' ) );
		header( 'Content-Disposition: ' . ( $inline ? 'inline' : 'attachment' ) . '; filename="' . $filename . '"' );
		header( 'Content-Length: ' . strlen( $result['body'] ) );
		echo $result['body']; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- binary file body.
		exit;
	}

	// --- build ----------------------------------------------------------------

	/**
	 * Generate the doc for a range with the shul's saved edits applied underneath
	 * the visitor's own. Returns array{doc, engine_version} or WP_Error.
	 *
	 * Line overrides are keyed by rule_id, so one merged dict (visitor wins per
	 * key) is exact. Note edits are keyed by POSITION in the list the editor was
	 * shown, so they cannot be merged into one set — the visitor's indices refer
	 * to the already-shul-edited list. They are applied in order instead: the
	 * shul's inside build(), the visitor's on top of the result.
	 */
	private static function build_doc( $range, $overrides ) {
		$saved = self::saved_overrides( $range );
		$lines = $saved['lines'];
		foreach ( $overrides['lines'] as $key => $val ) {
			$lines[ $key ] = $val;
		}

		$built = TTCC_Zmanim_Sheet::build(
			$range['start'],
			$range['end'],
			array( 'lines' => $lines, 'notes' => $saved['notes'] )
		);
		if ( is_wp_error( $built ) ) {
			return $built;
		}
		// The list each block's note edits refer to, so a reopened week can show
		// the notes that were hidden.
		$built['notes_base'] = array();
		if ( ! empty( $overrides['notes'] ) ) {
			foreach ( ( isset( $built['doc']['blocks'] ) ? $built['doc']['blocks'] : array() ) as $block ) {
				$key = TTCC_Zmanim_Sheet::block_key( $block );
				if ( isset( $overrides['notes'][ $key ] ) ) {
					$built['notes_base'][ $key ] = isset( $block['notes'] ) ? array_values( (array) $block['notes'] ) : array();
				}
			}
			$built['doc'] = TTCC_Zmanim_Sheet::apply_note_edits( $built['doc'], $overrides['notes'] );
		}
		return $built;
	}

	// --- saved weeks ----------------------------------------------------------

	/** The Sundays of every week a range touches. */
	private static function range_weeks( $range ) {
		$weeks = array();
		$week  = self::week_of( $range['start'] );
		while ( $week <= $range['end'] ) {
			$weeks[] = $week;
			$week    = date_create( $week )->modify( '+7 days' )->format( 'Y-m-d' );
		}
		return $weeks;
	}

	/** The Sunday of the week an ISO date falls in. */
	private static function week_of( $date ) {
		$d = date_create( $date );
		if ( ! $d ) {
			return ''; // an impossible date ("2026-99-99") belongs to no week.
		}
		return $d->modify( '-' . (int) $d->format( 'w' ) . ' days' )->format( 'Y-m-d' );
	}

	/** Which week an override or note key belongs to ("day:…" keys included). */
	private static function key_week( $key ) {
		return self::week_of( substr( $key, strpos( $key, ':' ) + 1, 10 ) );
	}

	/**
	 * Lay the visitor's edits over the saved ones. $known lists the weeks the
	 * page has already loaded: for those, what it sends is the whole truth (a
	 * saved edit it leaves out was undone on screen). Any other week starts from
	 * its saved edits, which are handed back in 'loaded' for the page to adopt.
	 *
	 * 'stamp' identifies the saved state when the result is exactly that — no
	 * unsaved edits — which is what makes such a sheet cacheable.
	 */
	private static function with_saved( $range, $mine, $known ) {
		$known  = is_array( $known ) ? array_map( 'strval', $known ) : array();
		$weeks  = self::range_weeks( $range );
		$rows   = TTCC_Zmanim_Storage::get_week_edits( $weeks );
		$out    = array( 'lines' => array(), 'notes' => array() );
		$saved  = array( 'lines' => array(), 'notes' => array() );
		$loaded = array();
		$stamp  = array();

		foreach ( $weeks as $week ) {
			$row = isset( $rows[ $week ] ) ? $rows[ $week ] : null;
			if ( $row ) {
				$stamp[] = $week . ':' . $row['rev'];
				$saved['lines'] += $row['edits']['lines'];
				$saved['notes'] += $row['edits']['notes'];
			}
			if ( ! in_array( $week, $known, true ) ) {
				$loaded[ $week ] = $row ? self::public_week( $row ) : null;
				if ( $row ) {
					$out['lines'] += $row['edits']['lines'];
					$out['notes'] += $row['edits']['notes'];
				}
			}
		}
		foreach ( array( 'lines', 'notes' ) as $part ) {
			foreach ( $mine[ $part ] as $key => $val ) {
				if ( in_array( self::key_week( $key ), $weeks, true ) ) {
					$out[ $part ][ $key ] = $val;
				}
			}
		}
		$out['loaded'] = $loaded;
		$out['stamp']  = ( self::canonical( array( $out['lines'], $out['notes'] ) ) === self::canonical( array( $saved['lines'], $saved['notes'] ) ) )
			? 'w' . implode( ',', $stamp )
			: '';
		return $out;
	}

	/** Order-independent JSON, for comparing two edit sets. */
	private static function canonical( $value ) {
		$sort = function ( $v ) use ( &$sort ) {
			if ( ! is_array( $v ) ) {
				return $v;
			}
			if ( array_keys( $v ) !== range( 0, count( $v ) - 1 ) ) {
				ksort( $v );
			}
			return array_map( $sort, $v );
		};
		return (string) wp_json_encode( $sort( $value ) );
	}

	/** A saved week as the page sees it. Names only go to signed-in visitors. */
	private static function public_week( $row ) {
		$named    = is_user_logged_in();
		$versions = array();
		foreach ( $row['history'] as $h ) {
			$versions[] = array(
				'rev'   => (int) $h['rev'],
				'at'    => (string) $h['at'],
				'by'    => $named ? (string) $h['by'] : '',
				'count' => count( (array) $h['edits']['lines'] ) + count( (array) $h['edits']['notes'] ),
			);
		}
		return array(
			'rev'      => $row['rev'],
			'at'       => $row['updated_at'],
			'by'       => $named ? $row['updated_by'] : '',
			'lines'    => (object) $row['edits']['lines'],
			'notes'    => (object) $row['edits']['notes'],
			'versions' => $versions,
		);
	}

	/**
	 * Save changes: {"changes":{"lines":{key:edit|null},"notes":{key:edit|null}}}.
	 * Only what changed is sent; null puts a line back to its calculated state.
	 * Returns every touched week as now stored, other people's edits included.
	 */
	public static function rest_save( WP_REST_Request $req ) {
		$throttled = self::throttle( 'save', self::THROTTLE_SAVE );
		if ( is_wp_error( $throttled ) ) {
			return $throttled;
		}
		$raw   = $req->get_param( 'changes' );
		$raw   = is_array( $raw ) ? $raw : array();
		$clean = self::sanitize_overrides( $raw );
		$weeks = array();
		foreach ( array( 'lines', 'notes' ) as $part ) {
			$given = ( isset( $raw[ $part ] ) && is_array( $raw[ $part ] ) ) ? array_slice( $raw[ $part ], 0, self::MAX_LINE_EDITS, true ) : array();
			foreach ( $given as $key => $val ) {
				$key = (string) $key;
				$ok  = ( 'lines' === $part ) ? self::is_scoped_line_key( $key ) : self::is_block_key( $key );
				if ( ! $ok ) {
					continue;
				}
				$date = substr( $key, strpos( $key, ':' ) + 1, 10 );
				if ( ! wp_checkdate( (int) substr( $date, 5, 2 ), (int) substr( $date, 8, 2 ), (int) substr( $date, 0, 4 ), $date )
					|| ! TTCC_Zmanim_Shabbos::in_window( $date ) ) {
					continue;
				}
				if ( null === $val ) {
					$weeks[ self::key_week( $key ) ][ $part ][ $key ] = null;
				} elseif ( isset( $clean[ $part ][ $key ] ) ) {
					$weeks[ self::key_week( $key ) ][ $part ][ $key ] = $clean[ $part ][ $key ];
				}
			}
		}
		if ( ! $weeks || count( $weeks ) > 60 ) {
			return new WP_Error( 'ttcc_nothing', __( 'There was nothing to save.', 'ttcc-zmanim' ), array( 'status' => 400 ) );
		}

		$user = wp_get_current_user();
		$by   = ( $user && $user->exists() ) ? $user->display_name : '';
		$out  = array();
		foreach ( $weeks as $week => $change ) {
			$row = TTCC_Zmanim_Storage::update_week_edits(
				$week,
				function ( $edits ) use ( $change ) {
					foreach ( $change as $part => $items ) {
						foreach ( $items as $key => $val ) {
							if ( null === $val ) {
								unset( $edits[ $part ][ $key ] );
							} else {
								$edits[ $part ][ $key ] = $val;
							}
						}
						$edits[ $part ] = array_slice( $edits[ $part ], 0, self::MAX_LINE_EDITS, true );
					}
					return $edits;
				},
				$by
			);
			if ( ! $row ) {
				return new WP_Error( 'ttcc_save', __( 'The changes could not be saved. Please try again.', 'ttcc-zmanim' ), array( 'status' => 503 ) );
			}
			$out[ $week ] = self::public_week( $row );
		}
		return rest_ensure_response( array( 'saved' => $out ) );
	}

	/** Weeks that have saved changes, for the "reopen" list. */
	public static function rest_saved() {
		$out = array();
		foreach ( TTCC_Zmanim_Storage::list_week_edits() as $row ) {
			$out[] = array(
				'week'  => $row['week'],
				'at'    => $row['updated_at'],
				'by'    => is_user_logged_in() ? $row['updated_by'] : '',
				'count' => count( $row['edits']['lines'] ) + count( $row['edits']['notes'] ),
			);
		}
		return rest_ensure_response( array( 'weeks' => $out ) );
	}

	/** An earlier version of a week, for the page to load as unsaved changes. */
	public static function rest_version( WP_REST_Request $req ) {
		$week = (string) $req->get_param( 'week' );
		$rows = preg_match( '/^\d{4}-\d{2}-\d{2}$/', $week ) ? TTCC_Zmanim_Storage::get_week_edits( array( $week ) ) : array();
		foreach ( isset( $rows[ $week ] ) ? $rows[ $week ]['history'] : array() as $h ) {
			if ( (int) $h['rev'] === (int) $req->get_param( 'rev' ) ) {
				return rest_ensure_response( array(
					'lines' => (object) $h['edits']['lines'],
					'notes' => (object) $h['edits']['notes'],
				) );
			}
		}
		return new WP_Error( 'ttcc_no_version', __( 'That version is no longer kept.', 'ttcc-zmanim' ), array( 'status' => 404 ) );
	}

	/**
	 * The line/note edits of every saved timesheet overlapping the range.
	 *
	 * Only block-scoped keys ("week:<sunday>|<rule_id>" / "day:<date>|…") are
	 * taken: a legacy bare key applies sheet-wide, which would leak one week's
	 * correction into the visitor's other weeks. Sheets come back oldest-edit
	 * first, so the most recently saved one wins a collision.
	 */
	private static function saved_overrides( $range ) {
		$lines = array();
		$notes = array();

		foreach ( TTCC_Zmanim_Storage::find_all_overlapping( $range['start'], $range['end'] ) as $sheet ) {
			$saved = is_array( $sheet['overrides'] ) ? $sheet['overrides'] : array();
			if ( isset( $saved['lines'] ) && is_array( $saved['lines'] ) ) {
				foreach ( $saved['lines'] as $key => $val ) {
					if ( self::is_scoped_line_key( (string) $key ) && is_array( $val ) ) {
						$lines[ (string) $key ] = $val;
					}
				}
			}
			if ( isset( $saved['notes'] ) && is_array( $saved['notes'] ) ) {
				foreach ( $saved['notes'] as $key => $val ) {
					if ( self::is_block_key( (string) $key ) && is_array( $val ) ) {
						$notes[ (string) $key ] = $val;
					}
				}
			}
		}

		return array( 'lines' => $lines, 'notes' => $notes );
	}

	/**
	 * The house design: the default style preset if one is set, else the Settings
	 * defaults. The visitor only chooses the template (classic/modern) — no
	 * design field ever comes from the request.
	 *
	 * Content sizing is always "fill", whatever the preset says. In "fixed" mode
	 * the sheet prints at its base font size and only shrinks, so a light week
	 * ends halfway down the page — dead paper on the PDF and a mostly-empty
	 * WhatsApp image. Filling scales the whole block uniformly, so the design's
	 * proportions are untouched; it just grows to the page. The dashboard keeps
	 * its Fixed option for an operator who wants it.
	 */
	private static function house_design( $template ) {
		$presets = TTCC_Zmanim_Storage::get_presets();
		$name    = $presets['default'];
		$design  = ( '' !== $name && isset( $presets['items'][ $name ]['design'] ) )
			? $presets['items'][ $name ]['design']
			: TTCC_Zmanim_Settings::design_defaults();

		$design = TTCC_Zmanim_Sheet::sanitize_design( is_array( $design ) ? $design : array() );
		$design['fit_mode'] = 'fill';

		return array( 'template' => $template ) + $design;
	}

	// --- request validation ---------------------------------------------------

	/**
	 * Validate $start, cap the span, and keep it inside the public window.
	 * Returns array{start, end, weeks} or WP_Error.
	 *
	 * $start is taken as given — any weekday, not snapped to a Sunday. The
	 * range always ENDS on a Shabbos (the one that closes the $weeks'th week),
	 * so a mid-week start is a short first week: the engine clips it and
	 * prints nothing for the days before.
	 */
	private static function resolve_range( $start, $weeks ) {
		$start = trim( (string) $start );
		if ( ! preg_match( '/^\d{4}-\d{2}-\d{2}$/', $start ) ) {
			return new WP_Error( 'ttcc_bad_date', __( 'Pick a valid week.', 'ttcc-zmanim' ), array( 'status' => 400 ) );
		}
		$begin = date_create( $start );
		if ( ! $begin || $begin->format( 'Y-m-d' ) !== $start ) {
			return new WP_Error( 'ttcc_bad_date', __( 'Pick a valid week.', 'ttcc-zmanim' ), array( 'status' => 400 ) );
		}
		if ( ! TTCC_Zmanim_Shabbos::in_window( $start ) ) {
			return new WP_Error( 'ttcc_out_of_range', __( 'That week is outside the range this page covers.', 'ttcc-zmanim' ), array( 'status' => 400 ) );
		}
		$weeks = (int) $weeks;
		$weeks = max( 1, min( self::MAX_WEEKS, $weeks ) );

		// 'w' is 0 (Sunday) .. 6 (Shabbos): days left to this week's Shabbos,
		// then a whole week for each further week asked for.
		$end = date_create( $start );
		$end->modify( '+' . ( ( 6 - (int) $begin->format( 'w' ) ) + ( $weeks - 1 ) * 7 ) . ' days' );

		return array( 'start' => $start, 'end' => $end->format( 'Y-m-d' ), 'weeks' => $weeks );
	}

	private static function sanitize_template( $template ) {
		return ( 'modern' === $template ) ? 'modern' : 'classic';
	}

	/** '' = normal weekly pages; 'flow' = everything on one page (Tishrei). */
	private static function sanitize_layout( $layout ) {
		return ( 'flow' === $layout ) ? 'flow' : '';
	}

	/**
	 * Whitelist a front-end override payload down to {lines, notes}: block-scoped
	 * keys, HH:MM times, plain-text labels, capped counts. Design keys, arbitrary
	 * line fields and unscoped (sheet-wide) keys are all dropped.
	 */
	public static function sanitize_overrides( $raw ) {
		$raw = is_array( $raw ) ? $raw : array();
		$out = array( 'lines' => array(), 'notes' => array() );

		$lines = ( isset( $raw['lines'] ) && is_array( $raw['lines'] ) ) ? $raw['lines'] : array();
		foreach ( $lines as $key => $val ) {
			if ( count( $out['lines'] ) >= self::MAX_LINE_EDITS ) {
				break;
			}
			$key = (string) $key;
			if ( ! self::is_scoped_line_key( $key ) || ! is_array( $val ) ) {
				continue;
			}
			$rule_id = substr( $key, strpos( $key, '|' ) + 1 );
			if ( self::SCHOOL_HOLIDAYS_KEY === $rule_id ) {
				$line = ( 0 === strpos( $key, 'week:' ) ) ? self::sanitize_school_holidays( $val ) : null;
			} else {
				$line = ( 0 === strpos( $rule_id, 'add:' ) )
					? self::sanitize_added_line( $val, $rule_id )
					: self::sanitize_line_edit( $val );
			}
			if ( null !== $line ) {
				$out['lines'][ $key ] = $line;
			}
		}

		$notes = ( isset( $raw['notes'] ) && is_array( $raw['notes'] ) ) ? $raw['notes'] : array();
		foreach ( $notes as $key => $edit ) {
			if ( count( $out['notes'] ) >= self::MAX_NOTE_BLOCKS ) {
				break;
			}
			if ( ! self::is_block_key( (string) $key ) || ! is_array( $edit ) ) {
				continue;
			}
			$removed = array();
			$raw_rm  = ( isset( $edit['removed'] ) && is_array( $edit['removed'] ) ) ? $edit['removed'] : array();
			foreach ( $raw_rm as $index ) {
				$index = (int) $index;
				if ( $index >= 0 && $index < 200 && ! in_array( $index, $removed, true ) ) {
					$removed[] = $index;
				}
			}
			$added  = array();
			$raw_ad = ( isset( $edit['added'] ) && is_array( $edit['added'] ) ) ? $edit['added'] : array();
			foreach ( $raw_ad as $text ) {
				if ( count( $added ) >= self::MAX_ADDED_NOTES ) {
					break;
				}
				$text = self::plain_text( $text, 300 );
				if ( '' !== $text ) {
					$added[] = $text;
				}
			}
			if ( $removed || $added ) {
				$out['notes'][ (string) $key ] = array( 'removed' => $removed, 'added' => $added );
			}
		}

		return $out;
	}

	/**
	 * The week's school-holiday days: {"days":["Mon.", …]}, Mon.–Fri. only, in
	 * the engine's own printed abbreviations (engine/assemble.py
	 * school_holiday_days). Not a line edit — it rides under a reserved rule id
	 * so it is scoped, saved and merged exactly as one. An EMPTY list is kept:
	 * it is how a visitor unticks a day the shul's saved sheet had ticked.
	 */
	private static function sanitize_school_holidays( $val ) {
		$raw = ( isset( $val['days'] ) && is_array( $val['days'] ) ) ? $val['days'] : null;
		if ( null === $raw ) {
			return null;
		}
		$days = array();
		foreach ( self::SCHOOL_DAYS as $day ) {
			if ( in_array( $day, $raw, true ) ) {
				$days[] = $day;
			}
		}
		return array( 'days' => $days );
	}

	/** {"suppress":true}, or {"time":"HH:MM"} and/or {"day_spec":"Mon. & Wed."}. */
	private static function sanitize_line_edit( $val ) {
		if ( ! empty( $val['suppress'] ) ) {
			return array( 'suppress' => true );
		}
		$time = self::sanitize_time( isset( $val['time'] ) ? $val['time'] : '' );
		$days = self::sanitize_day_spec( isset( $val['day_spec'] ) ? $val['day_spec'] : '' );
		$line = array();
		if ( '' !== $time ) {
			$line['time'] = $time;
		}
		if ( '' !== $days ) {
			$line['day_spec'] = $days;
		}
		return $line ? $line : null;
	}

	/**
	 * A printed day range ("Mon.–Wed., Fri."), or '' if it is not one the engine
	 * can read back (engine/assemble.py expand_day_spec).
	 */
	private static function sanitize_day_spec( $value ) {
		$day  = '(?:Sun\.|Mon\.|Tues\.|Wed\.|Thurs\.|Fri\.)';
		$part = $day . '(?:(?: & |–)' . $day . ')?';
		$value = trim( (string) $value );
		return preg_match( '/^' . $part . '(?:, ' . $part . ')*$/u', $value ) ? $value : '';
	}

	/** A manually added line, rebuilt field by field (never passed through). */
	private static function sanitize_added_line( $val, $rule_id ) {
		$label = self::plain_text( isset( $val['label'] ) ? $val['label'] : '', 120 );
		if ( '' === $label ) {
			return null;
		}
		$kind = ( isset( $val['kind'] ) && 'freetext' === $val['kind'] ) ? 'freetext' : 'minyan';
		$time = self::sanitize_time( isset( $val['time'] ) ? $val['time'] : '' );
		if ( 'minyan' === $kind && '' === $time ) {
			return null; // a timed line without a valid time would print blank.
		}
		$section  = self::plain_text( isset( $val['section'] ) ? $val['section'] : '', 90 );
		$day_spec = self::plain_text( isset( $val['day_spec'] ) ? $val['day_spec'] : '', 40 );
		$date     = ( isset( $val['date'] ) && preg_match( '/^\d{4}-\d{2}-\d{2}$/', (string) $val['date'] ) ) ? (string) $val['date'] : null;

		$line = array(
			'rule_id'   => $rule_id,
			'section'   => ( '' !== $section ) ? $section : null,
			'label'     => $label,
			'kind'      => $kind,
			'day_spec'  => ( '' !== $day_spec ) ? $day_spec : null,
			'date'      => $date,
			'time'      => ( 'freetext' === $kind ) ? '' : $time,
			'qualifier' => null,
			'source'    => 'manual',
		);
		if ( isset( $val['after'] ) && preg_match( '/^[A-Za-z0-9_.:\-]{1,64}$/', (string) $val['after'] ) ) {
			$line['after'] = (string) $val['after'];
		}
		return $line;
	}

	private static function sanitize_time( $value ) {
		$value = trim( (string) $value );
		return preg_match( '/^(?:[01]\d|2[0-3]):[0-5]\d$/', $value ) ? $value : '';
	}

	/** Tag-stripped, single-line text, truncated without splitting a character. */
	private static function plain_text( $value, $max ) {
		$text = wp_strip_all_tags( (string) $value );
		// /u fails (returns null) on malformed UTF-8; fall back to a byte-wise
		// collapse so a mangled label degrades instead of becoming null.
		$flat = preg_replace( '/\s+/u', ' ', $text );
		if ( null === $flat ) {
			$flat = preg_replace( '/\s+/', ' ', $text );
		}
		$flat = trim( (string) $flat );
		return function_exists( 'mb_substr' ) ? mb_substr( $flat, 0, $max ) : substr( $flat, 0, $max );
	}

	/** "week:2026-08-02" / "day:2026-08-04". */
	private static function is_block_key( $key ) {
		return (bool) preg_match( '/^(?:week|day):\d{4}-\d{2}-\d{2}$/', $key );
	}

	/** A block key plus a rule id: "week:2026-08-02|weekday_mincha". */
	private static function is_scoped_line_key( $key ) {
		return (bool) preg_match( '/^(?:week|day):\d{4}-\d{2}-\d{2}\|[A-Za-z0-9_.:\-]{1,64}$/', $key );
	}

	// --- caching + throttling -------------------------------------------------

	/**
	 * Cache key for a sheet with no UNSAVED edits, or '' when the visitor has some
	 * (those are one-off and never cached — see with_saved). Saved-sheet ids/timestamps are folded in, so
	 * an admin re-saving a week invalidates the front-end copy immediately.
	 */
	private static function cache_key( $bucket, $range, $overrides ) {
		if ( '' === $overrides['stamp'] ) {
			return '';
		}
		$stamp = array( $overrides['stamp'] );
		foreach ( TTCC_Zmanim_Storage::find_all_overlapping( $range['start'], $range['end'] ) as $sheet ) {
			$stamp[] = $sheet['id'] . '@' . $sheet['updated_at'];
		}
		$set = TTCC_Zmanim_Storage::get_active_profile_set();
		if ( $set ) {
			$stamp[] = 'p' . $set['id'] . '@' . $set['updated_at'];
		}
		return 'ttcc_gen_' . md5( implode( '|', array(
			$bucket,
			$range['start'],
			$range['end'],
			TTCC_ZMANIM_VERSION,
			implode( ',', $stamp ),
		) ) );
	}

	/**
	 * Fixed-window per-IP throttle. Timesheet managers are exempt. Returns null
	 * when the request may proceed, or a 429 WP_Error.
	 */
	private static function throttle( $bucket, $limit ) {
		if ( current_user_can( TTCC_ZMANIM_CAP ) ) {
			return null;
		}
		$key   = 'ttcc_gen_rl_' . $bucket . '_' . md5( self::client_ip() . '|' . wp_salt() );
		$count = (int) get_transient( $key );
		if ( $count >= $limit ) {
			return new WP_Error(
				'ttcc_throttled',
				__( 'Too many timesheets in a short time. Please wait a minute and try again.', 'ttcc-zmanim' ),
				array( 'status' => 429 )
			);
		}
		set_transient( $key, $count + 1, self::THROTTLE_WINDOW );
		return null;
	}

	/** REMOTE_ADDR only — forwarded headers are visitor-controlled. */
	private static function client_ip() {
		$ip = isset( $_SERVER['REMOTE_ADDR'] ) ? (string) wp_unslash( $_SERVER['REMOTE_ADDR'] ) : '';
		return filter_var( $ip, FILTER_VALIDATE_IP ) ? $ip : 'unknown';
	}

	/** Turn a service failure into a 503 the front end can explain. */
	private static function as_error( WP_Error $err ) {
		$data   = $err->get_error_data();
		$status = ( is_array( $data ) && isset( $data['status'] ) && (int) $data['status'] >= 400 ) ? (int) $data['status'] : 503;
		return new WP_Error( 'ttcc_service', $err->get_error_message(), array( 'status' => $status ) );
	}
}
