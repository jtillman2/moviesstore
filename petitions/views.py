from django.shortcuts import render

# Create your views here.
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction, IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render, redirect
from django.views.generic import ListView, CreateView

from .models import Petition, PetitionVote

# Define form inline (instead of forms.py)
class PetitionForm(forms.ModelForm):
    class Meta:
        model = Petition
        fields = ["title", "description"]


class PetitionListView(ListView):
    model = Petition
    template_name = "petitions/list.html"
    context_object_name = "petitions"
    paginate_by = 10

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["template_data"] = {"title": "Petitions"}
        return ctx


class PetitionCreateView(LoginRequiredMixin, CreateView):
    model = Petition
    form_class = PetitionForm
    template_name = "petitions/create.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["template_data"] = {"title": "New Petition"}
        return ctx

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Your petition has been posted! People can vote now.")
        return super().form_valid(form)


def petition_detail(request, slug):
    petition = get_object_or_404(Petition, slug=slug)
    user_has_voted = False
    if request.user.is_authenticated:
        user_has_voted = PetitionVote.objects.filter(petition=petition, user=request.user).exists()
    return render(request, "petitions/detail.html", {
        "petition": petition,
        "user_has_voted": user_has_voted,
        "template_data": {"title": petition.title},
    })


@login_required
def toggle_vote(request, slug):
    petition = get_object_or_404(Petition, slug=slug)
    if request.method != "POST":
        return redirect(petition.get_absolute_url())
    try:
        with transaction.atomic():
            vote, created = PetitionVote.objects.get_or_create(petition=petition, user=request.user)
            if created:
                messages.success(request, "Vote added.")
            else:
                vote.delete()
                messages.info(request, "Vote removed.")
    except IntegrityError:
        messages.error(request, "Could not update vote. Please try again.")
    return HttpResponseRedirect(petition.get_absolute_url())
