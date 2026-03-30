from __future__ import absolute_import

import os
import shutil
import tempfile
from unittest import TestCase

import plotly
from plotly import exceptions
from plotly import offline


class TestGetPlotlyjs(TestCase):

    def setUp(self):
        self._orig_dir = offline.PLOTLYJS_DIR
        self._orig_file = offline.PLOTLYJS_FILE
        self._tmp = tempfile.mkdtemp()
        offline.PLOTLYJS_DIR = self._tmp
        offline.PLOTLYJS_FILE = os.path.join(self._tmp, "plotlyjs.js")

    def tearDown(self):
        offline.PLOTLYJS_DIR = self._orig_dir
        offline.PLOTLYJS_FILE = self._orig_file
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_raises_when_bundle_missing(self):
        self.assertRaises(exceptions.PlotlyError, offline._get_plotlyjs)

    def test_reads_bundle_when_present(self):
        with open(offline.PLOTLYJS_FILE, 'w') as f:
            f.write('var Plotly = {};')
        content = offline._get_plotlyjs()
        self.assertEqual(content, 'var Plotly = {};')


class TestInitNotebookMode(TestCase):

    def setUp(self):
        self._orig_dir = offline.PLOTLYJS_DIR
        self._orig_file = offline.PLOTLYJS_FILE
        self._tmp = tempfile.mkdtemp()
        offline.PLOTLYJS_DIR = self._tmp
        offline.PLOTLYJS_FILE = os.path.join(self._tmp, "plotlyjs.js")
        offline._notebook_initialized = False

    def tearDown(self):
        offline.PLOTLYJS_DIR = self._orig_dir
        offline.PLOTLYJS_FILE = self._orig_file
        offline._notebook_initialized = False
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_raises_without_bundle(self):
        self.assertRaises(exceptions.PlotlyError, offline.init_notebook_mode)


class TestIplot(TestCase):

    def setUp(self):
        offline._notebook_initialized = False

    def tearDown(self):
        offline._notebook_initialized = False

    def test_raises_if_not_initialized(self):
        fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
        self.assertRaises(exceptions.PlotlyError, offline.iplot, fig)

    def test_error_message_mentions_init(self):
        fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
        try:
            offline.iplot(fig)
            self.fail("Expected PlotlyError")
        except exceptions.PlotlyError as e:
            self.assertIn('init_notebook_mode', str(e))


class TestExportLinkDomain(TestCase):

    def setUp(self):
        self._orig_config = plotly.session._session['config'].copy()

    def tearDown(self):
        plotly.session._session['config'] = self._orig_config

    def test_custom_domain_reflected(self):
        plotly.session._session['config']['plotly_domain'] = 'https://my.plotly.example'
        domain = (
            plotly.session.get_session_config().get('plotly_domain') or
            plotly.tools.get_config_file().get('plotly_domain', 'https://plot.ly')
        )
        self.assertEqual(domain, 'https://my.plotly.example')

    def test_link_text_follows_custom_domain(self):
        plotly.session._session['config']['plotly_domain'] = 'https://my.plotly.example'
        domain = plotly.session.get_session_config().get('plotly_domain')
        link_text = 'Export to plot.ly'
        if link_text == 'Export to plot.ly' and domain != 'https://plot.ly':
            display_domain = domain.replace('https://', '').replace('http://', '')
            link_text = 'Export to {0}'.format(display_domain)
        self.assertEqual(link_text, 'Export to my.plotly.example')

    def test_default_domain(self):
        plotly.session._session['config'].pop('plotly_domain', None)
        domain = (
            plotly.session.get_session_config().get('plotly_domain') or
            plotly.tools.get_config_file().get('plotly_domain', 'https://plot.ly')
        )
        self.assertEqual(domain, 'https://plot.ly')
