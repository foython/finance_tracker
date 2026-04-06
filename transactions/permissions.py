from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'

class IsAnalystOrAdmin(permissions.BasePermission):
   
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['analyst', 'admin']

class IsOwnerOrAdmin(permissions.BasePermission):
   
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.user == request.user

class CanEditTransaction(permissions.BasePermission):
   
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS: 
            return request.user and request.user.is_authenticated
        
        return request.user and request.user.is_authenticated and request.user.role in ['analyst', 'admin']

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True 

        if request.user.role == 'admin':
            return True
        
        if request.user.role == 'analyst':
            return obj.user == request.user
            
        return False

class CanModifyCategory(permissions.BasePermission):
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS: 
            return request.user and request.user.is_authenticated 
        return request.user and request.user.is_authenticated and request.user.role in ['analyst', 'admin']

    def has_object_permission(self, request, view, obj):
     
        if request.method in permissions.SAFE_METHODS:
            return (request.user.role == 'admin' or
                    obj.user == request.user or
                    (obj.is_default and obj.user is None))

        if request.user.role == 'admin':
            return True
        
        if obj.user == request.user and not obj.is_default: 
            return True
            
        return False
