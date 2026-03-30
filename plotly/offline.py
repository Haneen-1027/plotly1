"""
offline
=======

This module provides offline functionality for rendering Plotly figures
inside IPython/Jupyter notebooks using a locally-served plotly.js bundle,
without requiring a connection to Plotly's servers.

"""
from __future__ import absolute_import

import os
import uuid
import sys

if sys.version[:3] == '2.6':
    import simplejson as json
else:
    import json

import requests

from plotly import utils, tools, exceptions, session

# Directory where the plotly.js bundle is stored
PLOTLYJS_DIR = os.path.join(os.path.expanduser("~"), ".plotly")
PLOTLYJS_FILE = os.path.join(PLOTLYJS_DIR, "plotlyjs.js")

# Default URL for the plotly.js bundle
PLOTLYJS_URL = "https://cdn.plot.ly/plotly-latest.min.js"

# Module-level flag tracking whether init_notebook_mode() has been called
# in the current kernel session
_notebook_initialized = False


def download_plotlyjs(url=None):
    """Download the plotly.js bundle and save it to ~/.plotly/plotlyjs.js.

    :param (str|optional) url: URL to download plotly.js from.
        Default: https://cdn.plot.ly/plotly-latest.min.js

    """
    download_url = url or PLOTLYJS_URL
    if not os.path.exists(PLOTLYJS_DIR):
        os.makedirs(PLOTLYJS_DIR)

    response = requests.get(download_url)
    if response.status_code != 200:
        raise exceptions.PlotlyError(
            "Failed to download plotly.js from '{0}'. "
            "Status code: {1}".format(download_url, response.status_code)
        )
    with open(PLOTLYJS_FILE, 'wb') as f:
        f.write(response.content)


def _get_plotlyjs():
    """Read and return the contents of the local plotly.js bundle.

    Raises PlotlyError if the bundle has not been downloaded.

    """
    if not os.path.exists(PLOTLYJS_FILE):
        raise exceptions.PlotlyError(
            "The plotly.js bundle was not found at '{0}'. "
            "Use plotly.offline.download_plotlyjs() to download it."
            .format(PLOTLYJS_FILE)
        )
    with open(PLOTLYJS_FILE, 'r') as f:
        return f.read()


def init_notebook_mode():
    """Initialize offline mode in the current IPython/Jupyter notebook.

    This injects the plotly.js library into the notebook so that subsequent
    calls to ``plotly.offline.iplot`` can render figures locally without
    a network round-trip to Plotly's servers.

    Must be called once per kernel session before using
    ``plotly.offline.iplot``.

    Raises PlotlyError if the plotly.js bundle has not been downloaded
    (see ``plotly.offline.download_plotlyjs``).

    """
    global _notebook_initialized
    plotlyjs = _get_plotlyjs()

    try:
        from IPython.display import display, HTML
    except ImportError:
        raise exceptions.PlotlyError(
            "init_notebook_mode requires IPython/Jupyter. "
            "Install it with: pip install ipython"
        )

    display(HTML(
        '<script type="text/javascript">'
        + plotlyjs
        + '</script>'
    ))
    _notebook_initialized = True


def iplot(figure_or_data, show_link=True, link_text='Export to plot.ly'):
    """Render a Plotly figure locally inside an IPython/Jupyter notebook.

    ``init_notebook_mode()`` must have been called earlier in the kernel
    session, otherwise a ``PlotlyError`` is raised.

    :param (dict|list) figure_or_data: A Plotly figure dict or a list of
        trace dicts.
    :param (bool) show_link: If True, display an export link below the plot.
    :param (str) link_text: Text for the export link. If the session config
        has a non-default ``plotly_domain``, the default link text will
        reflect that domain instead of 'plot.ly'.

    """
    if not _notebook_initialized:
        raise exceptions.PlotlyError(
            "Offline mode has not been initialized for this notebook. "
            "Call plotly.offline.init_notebook_mode() before using "
            "plotly.offline.iplot()."
        )

    try:
        from IPython.display import display, HTML
    except ImportError:
        raise exceptions.PlotlyError(
            "iplot requires IPython/Jupyter. "
            "Install it with: pip install ipython"
        )

    figure = tools.return_figure_from_figure_or_data(figure_or_data, True)
    plotdivid = uuid.uuid4().hex

    # Determine the export link domain from session config
    plotly_domain = (
        session.get_session_config().get('plotly_domain') or
        tools.get_config_file().get('plotly_domain', 'https://plot.ly')
    )
    default_plotly_domain = 'https://plot.ly'
    if link_text == 'Export to plot.ly' and plotly_domain != default_plotly_domain:
        # Strip protocol for display
        display_domain = plotly_domain.replace('https://', '').replace('http://', '')
        link_text = 'Export to {0}'.format(display_domain)

    jdata = json.dumps(figure.get('data', []), cls=utils.PlotlyJSONEncoder)
    jlayout = json.dumps(figure.get('layout', {}), cls=utils.PlotlyJSONEncoder)

    link_html = ''
    if show_link:
        link_html = (
            '<div class="plotly-graph-link">'
            '<a href="{domain}" target="_blank">{text}</a>'
            '</div>'.format(domain=plotly_domain, text=link_text)
        )

    html_str = (
        '<div id="{id}" style="height: 525px; width: 100%;" '
        'class="plotly-graph-div"></div>'
        '<script type="text/javascript">'
        'Plotly.newPlot("{id}", {data}, {layout});'
        '</script>'
        '{link}'
    ).format(
        id=plotdivid,
        data=jdata,
        layout=jlayout,
        link=link_html,
    )

    display(HTML(html_str))
