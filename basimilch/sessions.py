from django.contrib import messages
from juntagrico_custom_sub.util.sessions import SignupManager as CustomSubSignupManager

from basimilch.depot_rules import NO_DEPOT_MESSAGE, depot_allows, error_message


class SignupManager(CustomSubSignupManager):
    def set(self, key, value):
        # the depot selection was submitted without a depot
        if key == 'depot' and not value:
            value = None
            messages.error(self.request, NO_DEPOT_MESSAGE)
        super().set(key, value)

    def get_next_page(self):
        # every signup step checks the next page, so this also catches
        # manipulated requests or subscription types changed after the depot was selected
        depot = self.depot()
        if depot is not None and not depot_allows(depot, self.subscriptions()):
            super().set('depot', None)  # shows its own message below
            messages.error(self.request, error_message(depot) + ' Bitte wähle ein anderes Depot.')
        return super().get_next_page()
