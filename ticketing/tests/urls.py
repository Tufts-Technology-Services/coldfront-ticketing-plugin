"""URLConf for the tests.

coldfront's `common/base.html` and navbars reverse a lot of core URL names, so the plugin's routes
are mounted alongside coldfront's real URLConf rather than on their own.
"""

from django.http import HttpResponse
from django.urls import include, path

from coldfront.config.urls import urlpatterns as coldfront_urlpatterns

urlpatterns = [
    *coldfront_urlpatterns,
    path("ticketing/", include("ticketing.urls")),
    # account_signup's page, which the added-user notice links to by name; ticketing doesn't import it
    path("hpc-account/signup/", lambda request: HttpResponse(), name="account-signup"),
]
