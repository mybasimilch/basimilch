from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from juntagrico import views_subscription
from juntagrico.entity.depot import Depot
from juntagrico.entity.subs import Subscription
from juntagrico.entity.subtypes import SubscriptionType
from juntagrico.view_decorators import primary_member_of_subscription

from basimilch.depot_rules import check_depot_allows


@primary_member_of_subscription
def depot_change(request, subscription_id):
    """
    juntagrico's depot change, but rejects depots that do not allow the delivery interval of the subscription.
    Checks the same parts that are used to disable depots in the selection.
    """
    if request.method == 'POST':
        subscription = get_object_or_404(Subscription, id=subscription_id)
        depot = get_object_or_404(Depot, id=request.POST.get('depot'))
        types = SubscriptionType.objects.filter(id__in=subscription.active_and_future_parts.values('type'))
        try:
            check_depot_allows(depot, types)
        except ValidationError as e:
            messages.error(request, e.message + ' Bitte wähle ein anderes Depot.')
            return redirect('depot-change', subscription_id=subscription_id)
    return views_subscription.depot_change(request, subscription_id=subscription_id)
