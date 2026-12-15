from django.urls import re_path
from django.views.generic import DetailView, ListView
from rssgenerator.models import Rss
from rssgenerator.views import index, login, logout, rssSummary, rssStream, rssGallery, searchItem, itemSummary, itemGallery, localStoreRetrieve

urlpatterns = [
    re_path(r'^$', index, name='index'),
    re_path(r'^login$', login, name='login'),
    re_path(r'^logout$', logout, name='logout'),
    re_path(r'^(?P<rss_id>\d+)/$', rssSummary, name='rssSummary'),
    re_path(r'^(?P<rss_id>\d+)/rss/$', rssStream, name='rssStream'),
    re_path(r'^(?P<rss_id>\d+)/gallery$', rssGallery, name='rssGallery'),
    re_path(r'^(?P<rss_id>\d+)/search$', searchItem, name='searchItem'),
    re_path(r'^(?P<rss_id>\d+)/(?P<item_id>\d+)/summary$', itemSummary, name='itemSummary'),
    re_path(r'^(?P<rss_id>\d+)/(?P<item_id>\d+)/gallery$', itemGallery, name='itemGallery'),
    re_path(r'^(?P<rss_id>\d+)/localStore/(?P<item_id>\d+)/(?P<link_id>\d+)/get$', localStoreRetrieve, name='localStoreRetrieve')
]
