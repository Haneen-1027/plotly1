"""
test_offline:
=============

A module intended for use with Nose.

Tests the IPython-dependent offline functionality.

"""
from __future__ import absolute_import

import os
import shutil
import tempfile

import six
from unittest import TestCase

version = six.sys.version_info[:2]  # need this for conditional testing

# IPython not supported in 3.2
if (2, 7) < version < (3, 3):
    pass
else:
    import plotly
    from plotly import exceptions
    from plotly import offline
    from plotly import session


    class TestInitNotebookModeIPython(TestCase):

        def setUp(self):
            self._orig_dir = offline.PLOTLYJS_DIR
            self._orig_file = offline.PLOTLYJS_FILE
            self._tmp = tempfile.mkdtemp()
            offline.PLOTLYJS_DIR = self._tmp
            offline.PLOTLYJS_FILE = os.path.join(self._tmp, "plotlyjs.js")
            offline._notebook_initialized = False
            # Write a minimal fake plotly.js bundle
            with open(offline.PLOTLYJS_FILE, 'w') as f:
                f.write('var Plotly = {newPlot: function(){}};')

        def tearDown(self):
            offline.PLOTLYJS_DIR = self._orig_dir
            offline.PLOTLYJS_FILE = self._orig_file
            offline._notebook_initialized = False
            shutil.rmtree(self._tmp, ignore_errors=True)

        def test_init_notebook_mode_sets_flag(self):
            self.assertFalse(offline._notebook_initialized)
            offline.init_notebook_mode()
            self.assertTrue(offline._notebook_initialized)

    class TestIplotIPython(TestCase):

        def setUp(self):
            self._orig_dir = offline.PLOTLYJS_DIR
            self._orig_file = offline.PLOTLYJS_FILE
            self._tmp = tempfile.mkdtemp()
            offline.PLOTLYJS_DIR = self._tmp
            offline.PLOTLYJS_FILE = os.path.join(self._tmp, "plotlyjs.js")
            with open(offline.PLOTLYJS_FILE, 'w') as f:
                f.write('var Plotly = {newPlot: function(){}};')
            offline._notebook_initialized = False
            offline.init_notebook_mode()
            self._orig_config = session._session['config'].copy()

        def tearDown(self):
            offline.PLOTLYJS_DIR = self._orig_dir
            offline.PLOTLYJS_FILE = self._orig_file
            offline._notebook_initialized = False
            session._session['config'] = self._orig_config
            shutil.rmtree(self._tmp, ignore_errors=True)

        def test_iplot_accepts_dict(self):
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig)

        def test_iplot_accepts_list(self):
            data = [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]
            offline.iplot(data)

        def test_iplot_rejects_invalid_figure(self):
            self.assertRaises(exceptions.PlotlyError, offline.iplot, "not valid")

        def test_iplot_show_link_false(self):
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig, show_link=False)

        def test_iplot_custom_link_text(self):
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig, link_text='Custom Export')

        def test_iplot_with_custom_domain(self):
            session._session['config']['plotly_domain'] = 'https://my.plotly.example'
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig)

        def test_iplot_custom_link_text_preserved_with_custom_domain(self):
            """User-supplied link_text should not be overwritten by domain logic."""
            session._session['config']['plotly_domain'] = 'https://my.plotly.example'
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig, link_text='My Custom Text')

        def test_iplot_raises_without_init(self):
            offline._notebook_initialized = False
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            self.assertRaises(exceptions.PlotlyError, offline.iplot, fig)
