def classFactory(iface):
    from .osm_analyzer_plugin import OsmAnalyzerPlugin
    return OsmAnalyzerPlugin(iface)
