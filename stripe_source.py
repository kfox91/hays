import os

import dlt
from stripe import StripeClient


@dlt.source
def stripe():

    # key stored as shell variable for right now
    client = StripeClient(os.environ["STRIPE_API_KEY"])

    # list of endpoints to pull data from
    ENDPOINTS = {
    "charges": client.v1.charges,
    "customers": client.v1.customers,
    "invoices": client.v1.invoices,
    "subscriptions": client.v1.subscriptions,
    "coupons": client.v1.coupons
}

    # discounts have no list endpoint, so expand them inline (lands in <name>__discounts tables)
    EXPAND = {
    "invoices": ["data.discounts"],
    "subscriptions": ["data.discounts"]
}

    # create custom resource for each endpoint
    def get_resource(endpoint, expand, created=dlt.sources.incremental("created", initial_value=0)):

        # use watermark from 'created' field
        params = {
            "limit": 100, 
            "created": {"gte": created.last_value}, 
            "expand": expand}

        # paginate, sending dict objects to tables
        page = endpoint.list(params)
        while True:
            yield [obj.to_dict() for obj in page.data]
            if not page.has_more:
                break
            page = page.next_page()



    # call function for each resource
    for name, endpoint in ENDPOINTS.items():
        yield dlt.resource(get_resource, name=name, write_disposition='append', 
                           primary_key='id')(endpoint, EXPAND.get(name, []))





    # event type -> destination table
    EVENT_TABLES = {
        "customer.updated": "customers",
        "customer.subscription.updated": "subscriptions",
        "invoice.updated": "invoices",
        "coupon.updated": "coupons",
    }


    # declare single resource for all event types
    @dlt.resource(name="events", write_disposition="append", 
                  primary_key="_event_id", 
                  table_name=lambda row: EVENT_TABLES[row["_event_type"]])
    def events(created=dlt.sources.incremental("_event_created", initial_value=0)):

        params = {
            "limit": 100, 
            "created": {"gte": created.last_value}, 
            'types':list(EVENT_TABLES)}
                
        page = client.v1.events.list(params)
        while True:
            yield [
                {
                    # pass the data object within the event
                    **event.data.object.to_dict(),
                    # also add event related columns
                    "_event_id": event.id,
                    "_event_created": event.created,
                    "_event_type": event.type,
                }
                for event in page.data
            ]
            if not page.has_more:
                break
            page = page.next_page()


        
    # call function   
    yield events()










        
