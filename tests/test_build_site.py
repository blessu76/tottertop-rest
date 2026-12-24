import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin

from helpers import REPO
import build_site as bs
import check_sitemap as cs
from ipe_web_kit import langswitch, redirects


class SiteTests(unittest.TestCase):
    def test_games_json_drives_names(self):
        g = json.loads((REPO / "games.json").read_text(encoding="utf-8"))
        self.assertEqual(bs.DOMAIN, g["domain"])
        self.assertEqual((REPO / "CNAME").read_text().strip(), g["domain"])

    def test_all_languages_complete(self):
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        self.assertEqual(set(ctx.langs), set(bs.LANGS))

    def test_build_has_required_files(self):
        ctx = bs.make_ctx(REPO, require_all=True)[0]
        files = bs.build_all(ctx)
        for want in ("index.html", "404.html", "sitemap.xml", "robots.txt", "llms.txt"):
            self.assertIn(want, files)
        for l in ctx.langs:
            for slug in bs.PAGE_SLUGS:
                rel = bs.path_page(l, slug).lstrip("/") + "index.html"
                self.assertIn(rel, files, "%s/%s" % (l, slug))

    def test_missing_legal_translation_fails_default_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(REPO / "content", root / "content", ignore=shutil.ignore_patterns("journal"))
            (root / "content/pages/id/privacy.md").unlink()
            (root / "content/pages/th/terms.md").unlink()
            _, errs = bs.make_ctx(root)
        self.assertEqual(errs, ["missing pages/id/privacy.md", "missing pages/th/terms.md"])

    def test_legal_pages_match_english_facts(self):
        # every translation keeps the age limit (16), the iCloud line and the same legal-review markers as en,
        # so one grep for "[법무 확인 필요:" finds every open item in every language before the store submission
        marker = "[법무 확인 필요: "
        for slug, extra in (("privacy", "iCloud"), ("terms", None)):
            want = (REPO / "content/pages/en" / (slug + ".md")).read_text(encoding="utf-8").count(marker)
            self.assertGreater(want, 0)
            for lang in bs.LANGS:
                with self.subTest(lang=lang, slug=slug):
                    text = (REPO / "content/pages" / lang / (slug + ".md")).read_text(encoding="utf-8")
                    self.assertEqual(text.count(marker), want)
                    self.assertIn("16", text)
                    if extra:
                        self.assertIn(extra, text)
                    if lang not in bs.MAIN_LANGS:
                        self.assertRegex(text.split("---")[1], r"(?m)^translation_of: (en|ko)$")

    def test_contact_pages_do_not_claim_no_store_page(self):
        # The App Store page is public (2026-12-07) and every footer says "Out now on the App Store",
        # so no contact page may say there is no store page yet — the stale line must not come back.
        for lang in bs.LANGS:
            with self.subTest(lang=lang):
                text = (REPO / "content/pages" / lang / "contact.md").read_text(encoding="utf-8")
                for stale in ("no store page", "store page yet", "스토어 페이지", "ストアページ",
                              "Store-Seite", "página en la tienda", "page sur les stores",
                              "halaman toko", "página nas lojas", "หน้าร้านค้า",
                              "mağaza sayfası", "trang trên cửa hàng", "商店頁面"):
                    self.assertNotIn(stale, text)

    def test_sitemap_is_consistent(self):
        errs, urls = cs.check(REPO)
        self.assertEqual(errs, [])
        self.assertTrue(urls)

    def test_releases_redirects_to_each_home(self):
        files = bs.build_all(bs.make_ctx(REPO, require_all=True)[0])
        self.assertIn('url=%s/"' % bs.SITE, files["releases/index.html"])
        self.assertIn('url=%s/ja/"' % bs.SITE, files["ja/releases/index.html"])
        self.assertNotIn("/releases/", files["sitemap.xml"])


class JournalTests(unittest.TestCase):
    """Journal posts live in content/journal/<slug>.<lang>.md (all 12 languages, each with copy_review); validate and build them."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tt-journal-"))
        self.jdir = self.tmp / "content" / "journal"
        self.jdir.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _write(self, name, body, published="2026-11-10T12:00+09:00", **meta):
        lang = name.rsplit(".", 1)[0].rsplit(".", 1)[-1]  # a.en.md -> en
        meta = dict({"copy_review": "iris 2026-11-14"}, **meta)
        head = ["---", "slug: x", "lang: %s" % lang, "title: T", "description: D",
                "published: %s" % published]
        for k, v in meta.items():
            if v is None:
                continue
            head.append("%s: %s" % (k, v))
        head.append("---")
        (self.jdir / name).write_text("\n".join(head + ["", body]), encoding="utf-8")

    def test_pair_ok_and_newest_first(self):
        self._write("a.en.md", "body a")
        self._write("a.ko.md", "몸 a")
        self._write("b.en.md", "body b", published="2026-11-11T12:00+09:00")
        self._write("b.ko.md", "몸 b", published="2026-11-11T12:00+09:00")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(errs, [])
        self.assertEqual([p["slug"] for p in posts], ["b", "a"])

    def test_missing_ko_is_error(self):
        self._write("a.en.md", "body a")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("missing the ko version" in e for e in errs), errs)

    def test_mismatched_published_is_error(self):
        self._write("a.en.md", "body a", published="2026-11-10T12:00+09:00")
        self._write("a.ko.md", "몸 a", published="2026-11-10T13:00+09:00")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("same published time" in e for e in errs), errs)

    def test_missing_copy_review_is_error(self):
        self._write("a.en.md", "body a")
        self._write("a.ko.md", "몸 a", copy_review=None)
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("a.ko.md: copy_review" in e for e in errs), errs)

    def test_incomplete_post_fails_publish_gate(self):
        """en + ko only: loads fine, but make_ctx refuses it (kit check_post needs all 12 languages)"""
        root = self.tmp / "site"
        shutil.copytree(REPO, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (root / "content" / "journal" / "2026-11-10-what-tottertop-is.tr.md").unlink()
        ctx, errs = bs.make_ctx(root)
        self.assertTrue(any("언어판 없음: tr" in e for e in errs), errs)

    def test_bad_published_format_is_error(self):
        self._write("a.en.md", "body a", published="2026-11-10T12:00")
        self._write("a.ko.md", "몸 a", published="2026-11-10T12:00")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("published must be" in e for e in errs), errs)

    def test_unknown_lang_file_is_error(self):
        self._write("a.ru.md", "body")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("file name must be" in e for e in errs), errs)

    def test_reserved_slug_feed_is_error(self):
        (self.jdir / "feed.en.md").write_text(
            "---\nslug: feed\nlang: en\ntitle: T\ndescription: D\npublished: 2026-11-10T12:00+09:00\n---\nbody", encoding="utf-8")
        (self.jdir / "feed.ko.md").write_text(
            "---\nslug: feed\nlang: ko\ntitle: T\ndescription: D\npublished: 2026-11-10T12:00+09:00\n---\n몸", encoding="utf-8")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("must be lowercase" in e for e in errs), errs)

    def test_h1_in_body_is_error(self):
        self._write("a.en.md", "# A heading")
        self._write("a.ko.md", "# 제목")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(posts, [])
        self.assertTrue(any("must not contain a '# ' heading" in e for e in errs), errs)

    def _repo_copy(self):
        root = self.tmp / "site"
        shutil.copytree(REPO, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        return root

    def test_empty_journal_is_noindex_and_out_of_sitemap(self):
        root = self._repo_copy()
        shutil.rmtree(root / "content" / "journal", ignore_errors=True)
        ctx, errs = bs.make_ctx(root)
        self.assertEqual(errs, [])
        files = bs.build_all(ctx)
        self.assertIn("noindex", files["journal/index.html"])
        self.assertIn("noindex", files["ko/journal/index.html"])
        self.assertNotIn(bs.SITE + "/journal/", files["sitemap.xml"])
        self.assertNotIn(bs.SITE + "/ko/journal/", files["sitemap.xml"])

    def test_future_post_is_gated_by_make_ctx(self):
        """a post dated after `now` (KST) is validated but published nowhere"""
        import datetime as dt
        root = self._repo_copy()
        import re
        for f in sorted((root / "content" / "journal").glob("*.md")):  # every post moves to the future (the queue adds posts over time)
            f.write_text(re.sub(r"(?m)^published: \d{4}-\d{2}-\d{2}T", "published: 2027-01-01T", f.read_text(encoding="utf-8")), encoding="utf-8")
        early, errs = bs.make_ctx(root, now=dt.datetime(2026, 11, 10, 12, 0, tzinfo=bs.KST))
        self.assertEqual(errs, [])
        self.assertEqual(early.posts, [])
        files = bs.build_all(early)
        self.assertIn("noindex", files["journal/index.html"])
        self.assertNotIn(bs.SITE + "/journal/", files["sitemap.xml"])
        late, errs = bs.make_ctx(root, now=dt.datetime(2027, 1, 2, 12, 0, tzinfo=bs.KST))
        self.assertEqual(errs, [])
        self.assertEqual(len(late.posts), len(list((root / "content" / "journal").glob("*.en.md"))))

    def test_journal_built_in_all_languages(self):
        files = bs.build_all(bs.make_ctx(REPO, require_all=True)[0])
        slug = "2026-11-10-what-tottertop-is"
        for l in bs.LANGS:
            base = bs.lp(l).lstrip("/") + "/" if l != "en" else ""
            for rel in (base + "journal/index.html", base + "journal/feed.xml", base + "journal/%s/index.html" % slug):
                self.assertIn(rel, files)
        post = files["ja/journal/%s/index.html" % slug]
        self.assertIn('"inLanguage":"ja"', post)
        self.assertEqual(len(re.findall(r'rel="alternate" hreflang="', post)), 13)  # 12 + x-default
        self.assertIn('hreflang="x-default" href="%s/journal/%s/"' % (bs.SITE, slug), post)
        sm = files["sitemap.xml"]
        self.assertEqual(sm.count("<loc>%s/pt-BR/journal/%s/</loc>" % (bs.SITE, slug)), 1)


class HeaderFooterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = bs.make_ctx(REPO, require_all=True)[0]
        cls.files = bs.build_all(cls.ctx)

    def _block(self, text, tag, cls):
        m = re.search(r'<%s class="%s".*?</%s>' % (tag, cls, tag), text, re.S)
        self.assertIsNotNone(m, "%s.%s missing" % (tag, cls))
        return m.group(0)

    def test_nav_has_no_legal_links(self):
        for l in self.ctx.langs:
            nav = self._block(self.files[bs.path_home(l).lstrip("/") + "index.html"], "nav", "nav")
            for slug in ("privacy", "terms"):
                self.assertNotIn("/%s/" % slug, nav, "%s nav links %s" % (l, slug))

    def test_footer_links_privacy_terms_to_built_pages(self):
        for l in self.ctx.langs:
            footer = self._block(self.files[bs.path_home(l).lstrip("/") + "index.html"], "footer", "site-footer")
            for slug in ("privacy", "terms"):
                want = bs.path_page(l, slug)
                self.assertIn('href="%s"' % want, footer, "%s footer links %s" % (l, slug))
                self.assertIn(want.lstrip("/") + "index.html", self.files)

    def test_language_select_has_all_languages_and_current_selected(self):
        for l in self.ctx.langs:
            page = self.files[bs.path_home(l).lstrip("/") + "index.html"]
            header = self._block(page, "div", "tools")
            self.assertEqual(header.count("<select"), 1)
            sel = re.search(r'<select class="ipe-lang__select"[^>]*>(.*?)</select>', header, re.S)
            self.assertIsNotNone(sel)
            opts = re.findall(r'<option value="([^"]+)" lang="([^"]+)"( selected)?>', sel.group(1))
            self.assertEqual(len(opts), 12)
            self.assertEqual({o[1] for o in opts}, set(bs.LANGS))
            self.assertEqual([o[1] for o in opts if o[2]], [l])
            for value, _, _ in opts:
                self.assertIn(value.lstrip("/") + "index.html", self.files, value)
            self.assertIn('<noscript><nav class="ipe-lang__links"', header)

    def test_footer_has_no_language_switch(self):
        for l in self.ctx.langs:
            footer = self._block(self.files[bs.path_home(l).lstrip("/") + "index.html"], "footer", "site-footer")
            self.assertNotIn("<select", footer)
            self.assertNotIn("ipe-lang", footer)

    def test_detection_script_on_root_home_only(self):
        self.assertIn('<script src="%s" data-redirect defer></script>' % bs.LANG_JS, self.files["index.html"])
        for rel, text in self.files.items():
            if rel.endswith(".html") and rel != "index.html" and not rel.split("/")[0] in redirects.LEGACY_REDIRECTS:
                self.assertNotIn("ipe-lang.js", text, rel)
        self.assertEqual((REPO / "assets" / "ipe-lang.js").read_bytes(), langswitch.JS.read_bytes())

    def test_legacy_language_urls_redirect_and_stay_out_of_sitemap(self):
        self.assertIn('url=%s/pt-BR/"' % bs.SITE, self.files["pt/index.html"])
        self.assertIn('url=%s/zh-Hant/contact/"' % bs.SITE, self.files["zh/contact/index.html"])
        self.assertIn('url=%s/journal/"' % bs.SITE, self.files["ru/journal/index.html"])
        self.assertEqual(redirects.sitemap_leaks(self.files["sitemap.xml"]), [])

    def test_hreflang_links_kept(self):
        head = self.files["index.html"].split("</head>")[0]
        self.assertEqual(len(re.findall(r'rel="alternate" hreflang="[^"]+"', head)), len(bs.LANGS) + 1)

    def test_legal_language_links_stay_on_the_same_document(self):
        for slug in ("privacy", "terms"):
            paths = {lang: bs.path_page(lang, slug) for lang in self.ctx.langs}
            for lang, path in paths.items():
                with self.subTest(lang=lang, slug=slug):
                    page = self.files[path.lstrip("/") + "index.html"]
                    head = page.split("</head>")[0]
                    selects = re.findall(r'<option value="([^"]+)" lang="([^"]+)"( selected)?>', page)
                    self.assertCountEqual(selects, [(p, l, " selected" if l == lang else "") for l, p in paths.items()])
                    alternate_links = re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', head)
                    self.assertCountEqual(alternate_links, [(l, bs.url(p)) for l, p in paths.items()] +
                                          [("x-default", bs.url(paths["en"]))])

    def test_journal_json_ld_parses(self):
        pages = [f for f in self.files if f.endswith(".html")]
        for f in pages:
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.files[f], re.S):
                json.loads(block.replace("<\\/", "</"))


class AppStoreReleaseTests(unittest.TestCase):
    """The app is out on the App Store (id in games.json): every language's home page must show the release and link to the store."""

    @classmethod
    def setUpClass(cls):
        cls.ctx = bs.make_ctx(REPO, require_all=True)[0]
        cls.files = bs.build_all(cls.ctx)

    def test_every_home_has_one_shareable_store_action(self):
        for l in self.ctx.langs:
            rel = bs.path_home(l).lstrip("/") + "index.html"
            with self.subTest(lang=l):
                page = self.files[rel]
                self.assertEqual(page.count('id="app-store"'), 1)
                section = re.search(r'<section[^>]*id="app-store"[^>]*>.*?</section>', page, re.S)
                self.assertIsNotNone(section)
                store = re.findall(r'<a class="btn store" href="([^"]+)"', page)
                self.assertEqual(store, [bs.store_url(l, "web_hero")])
                self.assertIn('href="%s"' % store[0], section.group(0))

    def test_store_button_is_text_only(self):
        # &#63743; (the Apple glyph) can render as a box on non-Apple fonts; the CTA must be plain text
        for l in self.ctx.langs:
            with self.subTest(lang=l):
                self.assertNotIn("&#63743;", self.files[bs.path_home(l).lstrip("/") + "index.html"])

    def test_korean_uses_the_korean_storefront_everyone_else_the_generic_link(self):
        # evidence: apps.apple.com/kr/app/id... is the Korean storefront; the country-less link is owner-verified HTTP 200
        ko = self.files["ko/index.html"]
        self.assertIn('href="https://apps.apple.com/kr/app/apple-store/id%s?ct=web_hero&mt=8"' % bs.APP_STORE_ID, ko)
        self.assertNotIn('href="https://apps.apple.com/app/id', ko)
        for l in self.ctx.langs:
            if l == "ko":
                continue
            with self.subTest(lang=l):
                self.assertIn('href="%s"' % bs.store_url(l, "web_hero"), self.files[bs.path_home(l).lstrip("/") + "index.html"])

    def test_home_announces_iphone_availability(self):
        for l in self.ctx.langs:
            rel = bs.path_home(l).lstrip("/") + "index.html"
            page = self.files[rel]
            with self.subTest(lang=l):
                self.assertIn(bs.esc(self.ctx.t(l, "store_cta")), page)
                self.assertIn(bs.esc(self.ctx.t(l, "hero_note")), page)
                self.assertNotIn("Coming soon", page)

    def test_hero_shows_the_release_line_and_the_footer_links_the_store(self):
        # the one-line availability note (iOS out / Android coming) sits in the hero, and the footer carries the
        # second tracked store link; every real page gets the banner, while the retired-language redirect stubs
        # (pt zh ar hi ru — kit redirects, a different shape) do not.
        for l in self.ctx.langs:
            home = self.files[bs.path_home(l).lstrip("/") + "index.html"]
            with self.subTest(lang=l):
                self.assertIn(bs.esc(self.ctx.t(l, "hero_release")), home)
                self.assertIn(bs.ITUNES_BANNER, home)
                self.assertEqual(home.count('class="foot-store"'), 1)
                self.assertIn('href="%s"' % bs.store_url(l, "web_footer"), home)
        for rel, page in self.files.items():
            if not rel.endswith(".html") or "http-equiv" in page:
                continue  # skip the noindex redirect stubs
            with self.subTest(page=rel):
                self.assertIn(bs.ITUNES_BANNER, page)

    def test_store_links_carry_the_campaign_token_but_never_pt(self):
        # ct names the tapped place (web_hero / web_footer); pt is deliberately left out until its value is decided
        for l in self.ctx.langs:
            home = self.files[bs.path_home(l).lstrip("/") + "index.html"]
            with self.subTest(lang=l):
                self.assertIn("?ct=web_hero&mt=8", home)
                self.assertIn("?ct=web_footer&mt=8", home)
        for rel, page in self.files.items():
            if not rel.endswith(".html"):
                continue
            with self.subTest(page=rel):
                self.assertNotIn("ct=web_hero&amp;", page)
                self.assertNotIn("&amp;mt=8", page)

    def test_android_is_only_ever_announced_as_not_yet_out(self):
        # Owner request (2026-12-24): the home hero says iOS is out and Android is coming, in every language. The
        # rule below is about claims: no page may put Android (or its translations) within a release announcement,
        # the one place the release line itself names "Android coming soon" aside. It is not a ban on the word — a
        # journal post about making the game for both platforms may mention Android (2026-11-19-the-silent-switch does).
        # Only the words that FOLLOW the Android mention decide whether the sentence is a release claim: a claim
        # reads "…Android is out" / "Android 출시", while a negation right after it ("Android 준비 중", "Android
        # coming soon") reads as not-yet. Looking backwards would wrongly catch an unrelated "iOS 출시했고" before it,
        # so the window is the 40 characters after the mention.
        android_words = ("Android", "アンドロイド", "安卓", "แอนดรอยด์")
        release_words = ("출시", "配信", "推出", " disponib", " disponible", "verfügbar", "tersedia", "วางจำหน่าย",
                         "Đã có", "yayında", "available", "Out now", "Jetzt", "Ya ", "Já ", "Kini", "即将")
        negation_words = ("준비 중", "계획하고", "予定", "準備中", "計畫", "sigue en camino", "ainda vem",
                          "bientôt", "arrive", "folgt noch", "menyusul", "ตามมา", "đang tới", "yolda",
                          "still coming", "coming soon", "in Vorbereitung", "segera", "sắp ra mắt")
        all_release_lines = [bs.esc(self.ctx.t(l2, "hero_release")) for l2 in self.ctx.langs]
        for l in self.ctx.langs:
            home = self.files[bs.path_home(l).lstrip("/") + "index.html"]
            with self.subTest(lang=l):
                self.assertIn(bs.esc(self.ctx.t(l, "hero_release")), home)
        for rel, page in self.files.items():
            if not rel.endswith(".html") or "http-equiv" in page:
                continue
            with self.subTest(page=rel):
                claimable = page
                for line in all_release_lines:
                    claimable = claimable.replace(line, "")  # the availability line may name Android
                for word in android_words:
                    for m in re.finditer(re.escape(word), claimable):
                        after = claimable[m.end():m.end() + 40]
                        # a silent / vibrate setting is not a release claim (the 2026-12-24 sound post says the
                        # switches follow an Android phone's system setting — availability is not in question).
                        device_context = any(dw in after for dw in ("silent", "静音", "靜音", "vibrate", "震動",
                                                                     "der Stummschaltung", "silencioso", "en silencio",
                                                                     "vibration", "無音", "マナーモード"))
                        negation = any(nw in after for nw in negation_words)
                        self.assertFalse(any(rw in after for rw in release_words) and not device_context and not negation,
                                         "%s may not announce Android as out: [%s]…%s" % (rel, word, after))

    def test_hero_release_line_has_a_narrow_screen_rule(self):
        # the line sits on its own row between the lead and the CTA, and wraps instead of pushing the button:
        # a 30rem media query keeps it one readable size on 320/375px while the desktop rule stays the default.
        css = (REPO / "assets/site.css").read_text(encoding="utf-8")
        self.assertIn(".landing-hero p {", css)          # shared lead + release styling still exists
        self.assertIn(".landing-hero .landing-release {", css)
        self.assertRegex(css, r"@media \(max-width: 30rem\)\s*\{[^}]*\.landing-hero \.landing-release")
        # the release line keeps the lead's 44ch wrap (it must not set its own width) and is a block <p> above
        # the CTA, so on a 320px phone it wraps inside its own row and can never push the button sideways.
        rel_rule = re.search(r"\.landing-hero \.landing-release\s*\{([^}]*)\}", css).group(1)
        self.assertNotIn("width", rel_rule)
        self.assertNotIn("nowrap", rel_rule)

    def test_release_line_wraps_on_a_320px_phone_in_every_language(self):
        # 320px minus the .wrap padding leaves roughly 288px for the hero copy. No single unbreakable word may be
        # wider than that (a long token would widen the box and push the layout instead of wrapping).
        for l in self.ctx.langs:
            line = self.ctx.t(l, "hero_release")
            longest = max(line.split(), key=len)
            with self.subTest(lang=l, token=longest):
                # 288px / ~13px per char at the 320px rule ≈ 22 chars of headroom; 16 is a safe hard ceiling
                self.assertLessEqual(len(longest), 16, "word %r is too long to wrap cleanly at 320px" % longest)

    def test_game_json_ld_has_the_install_url(self):
        for f, text in self.files.items():
            if not f.endswith("index.html"):
                continue
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
                data = json.loads(block.replace("<\\/", "</"))
                for node in data.get("@graph", []):
                    if node.get("@type") == "VideoGame":
                        self.assertIn("installUrl", node, f)
                        self.assertIn(bs.APP_STORE_ID, node["installUrl"])


class HomeThemeTests(unittest.TestCase):
    def test_both_themes_share_a_localized_home(self):
        ctx = bs.make_ctx(REPO, require_all=True)[0]
        for lang in ctx.langs:
            with self.subTest(lang=lang):
                path, page = bs.build_home(ctx, lang)
                self.assertIn("<title>%s</title>" % bs.esc(ctx.t(lang, "home_title")), page)
                self.assertIn('<meta name="description" content="%s">' % bs.esc(ctx.t(lang, "home_desc")), page)
                self.assertEqual(page.count('role="switch"'), 1)
                self.assertIn('aria-label="%s"' % bs.esc(ctx.t(lang, "theme_night_switch")), page)
                self.assertIn('href="#play"', page)
                for post in ctx.posts_in(lang)[:bs.HOME_JOURNAL_CARDS]:
                    self.assertIn('href="%s"' % bs.path_post(lang, post["slug"]), page)
                sources = re.findall(r'<img src="([^"]*assets/home/[^"]+)"', page)
                paths = {}
                for src in sources:
                    self.assertFalse(src.startswith("/"))
                    url_path, _, query = src.partition("?")
                    resolved = urljoin(path, url_path)
                    paths.setdefault(resolved, []).append(query)
                    self.assertTrue((REPO / resolved.lstrip("/")).is_file(), src)
                    self.assertEqual(query, "v=%s" % bs.ASSET_V, src)
                self.assertCountEqual(
                    sorted(paths),
                    ["/assets/home/app-icon.webp", "/assets/home/block-tower.webp"]
                    + [f"/assets/home/{lang}/{name}.webp" for name in ("play", "night", "calendar", "leaderboard", "zone")],
                )
                # play.webp appears twice (the play stack and the Tilt-Free Zone gallery card) — both must carry the cache version
                self.assertEqual(len(paths[f"/assets/home/{lang}/play.webp"]), 2)

    def test_games_json_is_the_one_source_for_the_store_id(self):
        g = json.loads((REPO / "games.json").read_text(encoding="utf-8"))
        self.assertEqual(g["app_store_id"], bs.APP_STORE_ID)
        self.assertRegex(g["app_store_id"], r"^\d+$")


if __name__ == "__main__":
    unittest.main()
