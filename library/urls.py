from django.urls import path
from . import views

urlpatterns = [
    path('', views.BookListView.as_view(), name="home"),
    # ===== Auth =====
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),

    # ===== Book =====
    path('books/', views.BookListView.as_view(), name='book-list'),
    path('books/<int:pk>/', views.BookDetailView.as_view(), name='book-detail'),

    # ===== Borrow =====
    path('borrow/<int:book_id>/', views.BorrowBookView.as_view(), name='borrow-book'),
    path('my-borrows/', views.MyBorrowView.as_view(), name='my-borrows'),
    path('my-borrows/<int:pk>/return/', views.ReturnedBookView.as_view(), name='return-book'),

    # ===== Student Profile =====
    path('profile/', views.StudentProfileView.as_view(), name='student-profile'),
    path('profile/edit/', views.EditProfileView.as_view(), name='edit-profile'),

    # ===== Admin / Staff Student Management =====
    path('dashboard/students/', views.StudentListView.as_view(), name='student-list'),
    path('dashboard/students/add/', views.StudentCreateView.as_view(), name='student-add'),
    path('dashboard/students/<int:pk>/edit/', views.StudentUpdateView.as_view(), name='student-edit'),
    path('dashboard/students/<int:pk>/delete/', views.StudentDeleteView.as_view(), name='student-delete'),

    # ===== Admin / Staff Book Management =====
    path('dashboard/books/', views.AdminBookListView.as_view(), name='admin-book-list'),
    path('dashboard/books/add/', views.BookCreateView.as_view(), name='admin-book-add'),
    path('dashboard/books/<int:pk>/edit/', views.BookUpdateView.as_view(), name='admin-book-edit'),
    path('dashboard/books/<int:pk>/delete/', views.BookDeleteView.as_view(), name='admin-book-delete'),

    # ===== Admin / Staff Borrow Management =====
    path('dashboard/borrows/', views.AdminBorrowListView.as_view(), name='borrow-list'),
    path('dashboard/borrows/add/', views.BorrowCreateView.as_view(), name='borrow-add'),
    path('dashboard/borrows/<int:pk>/edit/', views.BorrowUpdateView.as_view(), name='borrow-edit'),
    path('dashboard/borrows/<int:pk>/delete/', views.BorrowDeleteView.as_view(), name='borrow-delete'),
]