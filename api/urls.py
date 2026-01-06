from django.urls import path
from .views import SignupView  
from rest_framework_simplejwt.views import TokenObtainPairView
from .views import ChooseRoleView
from .views import set_profile
from .views import save_hirer_company 
from .views import match_internships


urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', TokenObtainPairView.as_view(), name='login'),
     path('choose-role/', ChooseRoleView.as_view(), name='choose-role'),
      
     path('profile/', set_profile), 
     
       path('hirer-company/', save_hirer_company),
        path('match-internships/', match_internships),
]

