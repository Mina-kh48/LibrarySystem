from datetime import timedelta, date, timezone

from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView as DjangoLoginView, LogoutView as DjangoLogoutView
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, UpdateView, CreateView, DeleteView, TemplateView
from django.db.models import Q, Count

from . import forms
from .forms import StudentForm, EditProfileForm
from .models import Book, Borrow, Student



#----------------Book views-----------------
class BookListView(LoginRequiredMixin,ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'book_list'
    login_url = 'login'
    #send user to same page after logining user
    redirect_field_name = 'next'
    #show 10 books in every page
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()


        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(author__icontains=query) |
                Q(publisher__icontains=query) |
                Q(category__icontains=query)
            )


        start_year = self.request.GET.get('start_year')
        end_year = self.request.GET.get('end_year')


        if start_year and end_year:
            try:
                start_year_int = int(start_year)
                end_year_int = int(end_year)
                queryset = queryset.filter(publication_year__range=[start_year_int, end_year_int])
            except ValueError:
                pass

        queryset = queryset.order_by('-publication_year')
        return queryset

class BookDetailView(LoginRequiredMixin, DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book_detail'

    #add extra context data to the template, such as all Borrow records related to this book
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['borrows'] = self.object.borrows.all()
        return context


class BorrowBookView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def get(self, request, book_id):
        book = get_object_or_404(Book, id=book_id)
        user = request.user

        if book.available_copies < 1:
            messages.error(request, "No copies available to borrow.")
            return redirect('book-list')

        Borrow.objects.create(
            user=request.user,
            book=book,
            borrow_date=date.today(),
            return_date=date.today() + timedelta(days=14),
            status='Borrowed'
        )
        book.available_copies -= 1
        book.save()

        messages.success(request, f"You borrowed '{book.title}' successfully!")
        return redirect('my-borrows')


#----------------Borrow views-----------------
class MyBorrowView(LoginRequiredMixin, ListView):
    model = Borrow
    template_name = 'books/my_borrows.html'
    context_object_name = 'borrows'
    login_url = 'login'
    redirect_field_name = 'next'
    paginate_by = 10

    def get_queryset(self):
        #filtering student related borrows
        borrows = Borrow.objects.filter(user=self.request.user).order_by('-borrow_date')
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        if start_date and end_date:
            borrows = borrows.filter(borrow_date__range=[start_date,end_date])

        return borrows


class ReturnedBookView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def post(self, request, pk):
        borrow = get_object_or_404(Borrow, pk=pk, user=request.user)
        if borrow.status.lower() in ['borrowed' , 'Borrowed']:
            borrow.status = 'returned'
            borrow.return_date = timezone.now()
            borrow.save()

            book = borrow.book
            book.available_copies += 1
            book.save()
        return redirect('my-borrows')


#----------------Student views-----------------
class StudentProfileView(LoginRequiredMixin, DetailView):
    model = Student
    template_name = 'students/profile.html'
    context_object_name = 'student'
    login_url = 'login'
    redirect_field_name = 'next'

    def get_object(self, queryset=None):
        return Student.objects.get(user=self.request.user)


class EditProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = EditProfileForm
    template_name = 'students/edit_profile.html'
    login_url = 'login'
    redirect_field_name = reverse_lazy('student-profile')

    def get_object(self, queryset=None):
        return self.request.user
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['student'] = Student.objects.get(user=self.request.user)
        return kwargs

# ----------------Book CRUD views-----------------
class AdminBookListView(LoginRequiredMixin, UserPassesTestMixin,ListView):
    model = Book
    template_name = 'admin/book_list.html'
    context_object_name = 'books_list'
    login_url = 'login'
    redirect_field_name = 'next'
    paginate_by = 20

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_queryset(self):
        queryset = super().get_queryset()

        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(author__icontains=query) |
                Q(publisher__icontains=query) |
                Q(category__icontains=query)
            )

        start_year = self.request.GET.get('start_year')
        end_year = self.request.GET.get('end_year')
        if start_year and end_year:
            queryset = queryset.filter(publication_year__range=[start_year, end_year])

        queryset = queryset.order_by('-publication_year')

        return queryset

class BookCreateView(LoginRequiredMixin, UserPassesTestMixin,CreateView):
    model = Book
    fields = '__all__'
    login_url = 'login'
    template_name = 'admin/book_form.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff
    def get_success_url(self):
        return reverse_lazy('admin-book-list')


class BookUpdateView(LoginRequiredMixin, UserPassesTestMixin,UpdateView):
    model = Book
    fields = '__all__'
    login_url = 'login'
    template_name = 'admin/book_form.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('admin-book-list')


class BookDeleteView(LoginRequiredMixin, UserPassesTestMixin,DeleteView):
    model = Book
    fields = '__all__'
    login_url = 'login'
    template_name = 'admin/book_conf_de.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('admin-book-list')

# ----------------Student CRUD views-----------------
class StudentListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Student
    template_name = 'admin/student_list.html'
    context_object_name = 'students_list'
    login_url = 'login'
    redirect_field_name = 'next'
    paginate_by = 20

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(user__username__icontains=query)
        return queryset


class StudentCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Student
    form_class = StudentForm
    login_url = 'login'
    template_name = 'admin/student_form.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('student-list')


class StudentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Student
    form_class = StudentForm
    login_url = 'login'
    template_name = 'admin/student_form.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('student-list')


class StudentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Student
    fields = '__all__'
    login_url = 'login'
    template_name = 'admin/student_confirm_de.html'

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('student-list')

# ----------------Borrow CRUD views-----------------
class AdminBorrowListView(LoginRequiredMixin, UserPassesTestMixin,ListView):
    model = Borrow
    template_name = 'admin/borrow_list.html'
    context_object_name = 'borrows_list'
    login_url = 'login'
    paginate_by = 20

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff

    def get_queryset(self):
        queryset = super().get_queryset().order_by('-borrow_date')
        student_query = self.request.GET.get('student')
        book_query = self.request.GET.get('book')
        if student_query:
            queryset = queryset.filter(user__username__icontains=student_query)
        if book_query:
            queryset = queryset.filter(book__title__icontains=book_query)
        return queryset


class BorrowCreateView(CreateView):
    model = Borrow
    fields = ['user', 'book', 'borrow_date', 'return_date', 'status']
    template_name = 'admin/borrow_form.html'
    success_url = reverse_lazy('borrow-list')


class BorrowUpdateView(UpdateView):
    model = Borrow
    fields = ['user', 'book', 'borrow_date', 'return_date', 'status']
    template_name = 'admin/borrow_form.html'
    success_url = reverse_lazy('borrow-list')


class BorrowDeleteView(DeleteView):
    model = Borrow
    template_name = 'admin/borrow_confirm_delete.html'
    success_url = reverse_lazy('borrow-list')

#----------auth views------------
class LoginView(DjangoLoginView):
    template_name = 'admin/login.html'
    redirect_authenticated_user = True

class LogoutView(DjangoLogoutView):
    next_page = reverse_lazy('login')
