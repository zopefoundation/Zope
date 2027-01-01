"""Opt-in browser regressions.

Run with ZMI_BROWSER_TESTS=1 zope-testrunner -s zmi.styles.
"""

import os
import re
import unittest
from pathlib import Path


RESOURCES = Path(__file__).parent / 'resources'


@unittest.skipUnless(os.environ.get('ZMI_BROWSER_TESTS') == '1',
                     'Set ZMI_BROWSER_TESTS=1 to run Playwright tests')
class ZMIBrowserTests(unittest.TestCase):

    def setUp(self):
        from playwright.sync_api import sync_playwright

        self.playwright = sync_playwright().start()
        self.addCleanup(self.playwright.stop)
        self.browser = self.playwright.chromium.launch()
        self.addCleanup(self.browser.close)
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)

    def test_modal_help_text_is_not_parsed_as_html(self):
        self.page.set_content('''
            <dialog id="zmi-modal">
              <div class="dialog-header"></div>
              <div class="dialog-body"></div>
            </dialog>
        ''')
        self.page.add_script_tag(path=str(RESOURCES / 'jquery-4.1.0.min.js'))
        self.page.add_script_tag(path=str(RESOURCES / 'zmi_base.js'))
        for with_main in (False, True):
            with self.subTest(with_main=with_main):
                result = self.page.evaluate('''withMain => {
                    const body = document.querySelector('.dialog-body');
                    body.replaceChildren();
                    const container = withMain
                        ? body.appendChild(document.createElement('main'))
                        : body;
                    for (const text of [
                        '<img src=x onerror=alert(1)>', ' & more'
                    ]) {
                        const p = document.createElement('p');
                        p.className = 'form-help';
                        p.textContent = text;
                        container.appendChild(p);
                    }
                    fix_modern_modal_gui();
                    const help = body.querySelector('p.form-help');
                    return {
                        text: help.textContent,
                        children: help.children.length
                    };
                }''', with_main)
                self.assertEqual(result, {
                    'text': '<img src=x onerror=alert(1)> & more',
                    'children': 0,
                })

    def test_legacy_classes_at_responsive_breakpoints(self):
        self.page.set_content('''
            <body class="zmi"><main>
              <div class="form-group row">
                <label id="label" class="col-sm-3 col-md-2">Title</label>
                <div class="col-sm-9 col-md-10">
                  <input class="form-control">
                </div>
              </div>
              <span id="responsive" class="d-none d-sm-inline">Details</span>
              <span id="legacy-responsive" class="hidden-xs">Details</span>
              <span id="screen-reader" class="sr-only">Accessible label</span>
              <form id="inline-form" class="form-group form-inline">
                <label>Interval</label><input>
              </form>
              <input id="checkbox" class="form-check-input" type="checkbox">
              <div class="form-check">
                <input id="nested-checkbox" class="form-check-input"
                       type="checkbox">
              </div>
              <button id="button" class="btn btn-primary">Save</button>
              <span id="badge" class="badge badge-warning">Locked</span>
            </main></body>
        ''')
        self.page.add_style_tag(
            path=str(RESOURCES / 'bootstrap-6.0.0' / 'bootstrap.min.css'))
        self.page.add_style_tag(path=str(RESOURCES / 'zmi_base.css'))
        self.page.add_style_tag(content='* { transition: none !important; }')
        for width, display, fraction in (
                (400, 'none', 1), (700, 'inline', .25),
                (1000, 'inline', 1 / 6)):
            with self.subTest(width=width):
                self.page.set_viewport_size({'width': width, 'height': 800})
                styles = self.page.evaluate('''() => {
                    const label = document.querySelector('#label');
                    const style = id =>
                        getComputedStyle(document.getElementById(id));
                    return {
                        fraction: label.getBoundingClientRect().width /
                            label.parentElement.getBoundingClientRect().width,
                        display: style('responsive').display,
                        legacyDisplay: style('legacy-responsive').display,
                        hiddenWidth: style('screen-reader').width,
                        formDisplay: style('inline-form').display,
                        formWrap: style('inline-form').flexWrap,
                        checkboxPosition: style('checkbox').position,
                        nestedCheckboxPosition:
                            style('nested-checkbox').position,
                        buttonColor: style('button').backgroundColor,
                        badgeColor: style('badge').backgroundColor
                    };
                }''')
                self.assertAlmostEqual(styles['fraction'], fraction, delta=.01)
                self.assertEqual(styles['display'], display)
                self.assertEqual(styles['legacyDisplay'], display)
                self.assertEqual(styles['hiddenWidth'], '1px')
                self.assertEqual(styles['formDisplay'], 'flex')
                self.assertEqual(styles['formWrap'], 'wrap')
                self.assertEqual(styles['checkboxPosition'], 'static')
                self.assertEqual(styles['nestedCheckboxPosition'], 'absolute')
                self.assertEqual(styles['buttonColor'], 'rgb(255, 255, 255)')
                self.assertEqual(styles['badgeColor'], 'rgb(255, 193, 7)')

    def test_legacy_inline_form_layout(self):
        self.page.set_viewport_size({'width': 1000, 'height': 800})
        self.page.set_content('''
            <body class="zmi"><main>
              <form class="form-group form-inline">
                <label class="mx-3" for="interval">Interval</label>
                <input class="form-control mr-3" id="interval" size="3">
                <input class="btn btn-primary" type="submit" value="Start">
              </form>
            </main></body>
        ''')
        self.page.add_style_tag(
            path=str(RESOURCES / 'bootstrap-6.0.0' / 'bootstrap.min.css'))
        self.page.add_style_tag(path=str(RESOURCES / 'zmi_base.css'))
        label = self.page.locator('label').bounding_box()
        field = self.page.locator('#interval').bounding_box()
        submit = self.page.locator('[type=submit]').bounding_box()
        self.assertLess(label['x'] + label['width'], field['x'])
        self.assertLess(field['x'] + field['width'], submit['x'])
        self.assertAlmostEqual(field['y'], submit['y'], delta=2)

    def test_restored_upload_uses_text_for_filename(self):
        src = RESOURCES.parent.parent.parent
        templates = (
            'OFS/dtml/documentEdit.dtml',
            'OFS/dtml/fileEdit.dtml',
            'OFS/dtml/imageEdit.dtml',
            'Products/PageTemplates/www/ptEdit.zpt',
        )
        for path in templates:
            with self.subTest(template=path):
                template = (src / path).read_text()
                upload = re.search(
                    r'<div class="input-group" '
                    r'title="Select Local File for Uploading">'
                    r'.*?</form>', template, re.DOTALL).group()
                html = '<body class="zmi"><main><form>' + upload
                self.page.set_content(html + '</main></body>')
                bootstrap = RESOURCES / 'bootstrap-6.0.0' / 'bootstrap.min.css'
                self.page.add_style_tag(path=str(bootstrap))
                self.page.add_style_tag(path=str(RESOURCES / 'zmi_base.css'))
                self.page.add_script_tag(
                    path=str(RESOURCES / 'jquery-4.1.0.min.js'))
                file_input = self.page.get_by_label('Choose file')
                file_input.set_input_files({
                    'name': '<img src=x onerror=alert(1)>.txt',
                    'mimeType': 'text/plain',
                    'buffer': b'test',
                })
                self.assertEqual(
                    self.page.locator('.custom-file-label').inner_text(),
                    '<img src=x onerror=alert(1)>.txt')
                images = self.page.locator('.custom-file-label img')
                self.assertEqual(images.count(), 0)
                input_box = self.page.locator('#file-data').bounding_box()
                button_box = self.page.get_by_role(
                    'button', name='Upload File').bounding_box()
                self.assertGreater(input_box['width'], 100)
                self.assertLessEqual(
                    input_box['x'] + input_box['width'], button_box['x'] + 1)
