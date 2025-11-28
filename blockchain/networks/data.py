networks = dict()

NETWORK_LIST = []


def get_network_list():
    return networks.keys()


def register_network(name):
    def decorator(cls):
        networks[name] = cls()
        NETWORK_LIST.append(name)
        return cls

    return decorator
