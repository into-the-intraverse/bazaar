from http import HTTPStatus

STOCK = {"bolt-m6": 120, "nut-m6": 80}


def get_stock(sku=None):
    """GET /stock and GET /stock?sku=<sku>"""
    if sku is None:
        return HTTPStatus.OK, STOCK
    return HTTPStatus.OK, {sku: STOCK[sku]}
