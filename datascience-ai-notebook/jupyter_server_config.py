c = get_config()

c.ServerApp.contents_manager_class = "jupyterfs.MetaManager"
c.ServerApp.jpserver_extensions = {
      "jupyterfs.extension": True
    }
