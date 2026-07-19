from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings


def format_fcfa(amount):
    """Formate un montant en Francs CFA avec un espace comme séparateur de milliers (ex: 15 000 FCFA)."""
    return f"{int(amount):,}".replace(",", " ")


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing_page.html')

def pricing(request):
    is_pro = False
    if request.user.is_authenticated:
        is_pro = (request.user.profile.subscription_status == 'pro')
    return render(request, 'pricing.html', {
        'is_pro': is_pro,
        'plan_price': format_fcfa(settings.PLAN_PRICE_FCFA),
    })

@login_required
def checkout(request):
    profile = request.user.profile
    if profile.subscription_status == 'pro':
        messages.info(request, "Vous êtes déjà membre Pro !")
        return redirect('dashboard')
        
    if request.method == 'POST':
        # Simulate Stripe Payment Processing
        profile.subscription_status = 'pro'
        profile.save()
        messages.success(request, "Paiement validé avec succès ! Vous êtes désormais membre Pro.")
        return redirect('dashboard')
        
    return render(request, 'checkout.html', {
        'plan_price': format_fcfa(settings.PLAN_PRICE_FCFA),
    })

@login_required
def downgrade(request):
    profile = request.user.profile
    if profile.subscription_status == 'pro':
        profile.subscription_status = 'free'
        profile.save()
        messages.success(request, "Votre abonnement Pro a été annulé avec succès (simulation).")
    return redirect('dashboard')
