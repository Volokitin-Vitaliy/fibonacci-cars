from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = 'cars'

urlpatterns = [
    path('', views.home, name='home'),
    path('vehicles/', views.car_list, name='list'),
    path('new/', views.car_list, {'new': True}, name='new'),
    path('category/<str:fuel>/', views.car_list, name='fuel'),
    path('manufacturer/<slug:make_slug>/', views.car_list, name='make'),
    path('search/suggest/', views.search_suggest, name='search_suggest'),
    path('vehicle/<int:pk>/', views.car_detail, name='detail'),
    path('vehicle/<int:pk>/favorite/', views.toggle_favorite, name='favorite'),

    path('cabinet/', views.my_cars, name='my_cars'),
    path('favorites/', views.favorites_page, name='favorites'),
    path('partnership/', views.partnership_page, name='partnership'),
    path('projects/obsidian/', views.obsidian_page, name='obsidian'),  # linked from the footer only, not in sitemap
    path('sell/', views.car_create, name='add'),
    path('sell/saved/', views.draft_saved, name='draft_saved'),
    path('cabinet/add/', RedirectView.as_view(pattern_name='cars:add', query_string=True)),
    path('cabinet/<int:pk>/edit/', views.car_edit, name='edit'),
    path('cabinet/<int:pk>/delete/', views.car_delete, name='delete'),
    path('cabinet/<int:pk>/activate/', views.car_activate, name='activate'),
    path('cabinet/<int:pk>/deactivate/', views.car_deactivate, name='deactivate'),
    path('cabinet/packages/buy/', views.buy_package, name='buy_package'),
    path('cabinet/payment/success/', views.payment_success, name='payment_success'),
]
