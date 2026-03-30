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


    class TestOfflineIPython(TestCase):

        def setUp(self):
            self._orig_dir = offline.PLOTLYJS_DIR
            self._orig_file = offline.PLOTLYJS_FILE
            self._tmp = tempfile.mkdtemp()
            offline.PLOTLYJS_DIR = self._tmp
            offline.PLOTLYJS_FILE = os.path.join(self._tmp, "plotlyjs.js")
            offline._notebook_initialized = False
            self._orig_config = plotly.session._session['config'].copy()

        def tearDown(self):
            offline.PLOTLYJS_DIR = self._orig_dir
            offline.PLOTLYJS_FILE = self._orig_file
            offline._notebook_initialized = False
            plotly.session._session['config'] = self._orig_config
            shutil.rmtree(self._tmp, ignore_errors=True)

        def test_init_notebook_mode_injects_js(self):
            # Write a fake bundle and ensure init_notebook_mode runs and
            # flips the initialized flag when IPython is available.
            with open(offline.PLOTLYJS_FILE, 'w') as f:
                f.write('var Plotly = {newPlot: function(){}};')

            self.assertFalse(offline._notebook_initialized)
            offline.init_notebook_mode()
            self.assertTrue(offline._notebook_initialized)

        def test_iplot_renders_after_init(self):
            # Write a fake bundle, init, and ensure iplot runs without error.
            with open(offline.PLOTLYJS_FILE, 'w') as f:
                f.write('var Plotly = {newPlot: function(){}};')

            offline.init_notebook_mode()
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            # Should not raise now that we're initialized
            offline.iplot(fig)

        def test_iplot_custom_domain_link_text(self):
            # When a custom plotly_domain is set, iplot should still render
            # successfully and the domain override logic should not raise.
            with open(offline.PLOTLYJS_FILE, 'w') as f:
                f.write('var Plotly = {newPlot: function(){}};')

            offline.init_notebook_mode()
            plotly.session._session['config']['plotly_domain'] = \
                'https://my.plotly.example'
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            offline.iplot(fig)

        def test_iplot_raises_without_init(self):
            fig = {'data': [{'x': [1, 2], 'y': [3, 4], 'type': 'scatter'}]}
            self.assertRaises(exceptions.PlotlyError, offline.iplot, fig)
