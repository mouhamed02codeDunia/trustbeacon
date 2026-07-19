from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.clickjacking import xframe_options_exempt
from django.db.models import Avg
from django.http import HttpResponseForbidden, HttpResponseRedirect, HttpResponse
from django.urls import reverse
from .models import Space, Testimonial
from .forms import SpaceForm, TestimonialForm
from .qr_utils import generate_qr_code, generate_qr_poster, image_to_png_bytes
from .badge_utils import generate_badge_image


def _get_space_stats(space):
    """Note moyenne et nombre d'avis approuvés (= visibles publiquement) pour un Espace."""
    approved = space.testimonials.filter(is_approved=True)
    count = approved.count()
    avg = approved.aggregate(Avg('rating'))['rating__avg']
    avg = round(avg, 1) if avg else 0.0
    return avg, count


def _get_collection_url(request, space):
    """URL publique de la page de collecte d'avis pour un Espace donné."""
    domain = request.get_host()
    scheme = 'https' if request.is_secure() else 'http'
    return f"{scheme}://{domain}{reverse('submit_testimonial', args=[space.slug])}"

@login_required
def dashboard(request):
    spaces = request.user.spaces.all().order_by('-created_at')
    total_spaces = spaces.count()
    
    # Calculate stats
    total_testimonials = Testimonial.objects.filter(space__user=request.user).count()
    approved_testimonials = Testimonial.objects.filter(space__user=request.user, is_approved=True).count()
    
    avg_rating_data = Testimonial.objects.filter(space__user=request.user).aggregate(Avg('rating'))
    avg_rating = avg_rating_data['rating__avg']
    avg_rating = round(avg_rating, 1) if avg_rating else 0.0
    
    is_pro = request.user.profile.subscription_status == 'pro'
    can_create_space = is_pro or total_spaces < 1
    
    context = {
        'spaces': spaces,
        'total_spaces': total_spaces,
        'total_testimonials': total_testimonials,
        'approved_testimonials': approved_testimonials,
        'avg_rating': avg_rating,
        'is_pro': is_pro,
        'can_create_space': can_create_space,
    }
    return render(request, 'spaces/dashboard.html', context)

@login_required
def space_create(request):
    is_pro = request.user.profile.subscription_status == 'pro'
    total_spaces = request.user.spaces.count()
    
    if not is_pro and total_spaces >= 1:
        return redirect('pricing')
        
    if request.method == 'POST':
        form = SpaceForm(request.POST, request.FILES)
        if form.is_valid():
            space = form.save(commit=False)
            space.user = request.user
            space.save()
            return redirect('dashboard')
    else:
        form = SpaceForm()
    
    return render(request, 'spaces/space_form.html', {'form': form, 'title': "Créer un nouvel Espace"})

@login_required
def space_delete(request, slug):
    space = get_object_or_404(Space, slug=slug, user=request.user)
    if request.method == 'POST':
        space.delete()
        return redirect('dashboard')
    return render(request, 'spaces/space_confirm_delete.html', {'space': space})

@login_required
def space_detail(request, slug):
    space = get_object_or_404(Space, slug=slug, user=request.user)
    testimonials = space.testimonials.all().order_by('-created_at')
    
    # Get absolute URL for testimonial collection page
    collection_url = _get_collection_url(request, space)
    
    # Embed code templates
    domain = request.get_host()
    scheme = 'https' if request.is_secure() else 'http'
    embed_url = f"{scheme}://{domain}{reverse('widget_embed', args=[space.slug])}"
    iframe_code = f'<iframe src="{embed_url}" width="100%" height="500px" frameborder="0" style="border:none; border-radius:12px;"></iframe>'

    # Note moyenne + nombre d'avis pour le badge de confiance
    avg_rating, testimonial_count = _get_space_stats(space)
    avg_rating_display = f"{avg_rating:.1f}".replace('.', ',')
    badge_url = f"{scheme}://{domain}{reverse('badge_embed', args=[space.slug])}"
    badge_iframe_code = f'<iframe src="{badge_url}" width="340" height="90" frameborder="0" style="border:none;"></iframe>'
    
    context = {
        'space': space,
        'testimonials': testimonials,
        'collection_url': collection_url,
        'iframe_code': iframe_code,
        'avg_rating': avg_rating,
        'avg_rating_display': avg_rating_display,
        'testimonial_count': testimonial_count,
        'badge_iframe_code': badge_iframe_code,
    }
    return render(request, 'spaces/space_detail.html', context)

@login_required
def qr_code_image(request, slug):
    """QR code seul, en haute résolution, prêt à être intégré n'importe où."""
    space = get_object_or_404(Space, slug=slug, user=request.user)
    url = _get_collection_url(request, space)
    img = generate_qr_code(url, fill_color=space.accent_color or "#111827")
    response = HttpResponse(image_to_png_bytes(img).getvalue(), content_type="image/png")
    if request.GET.get('download'):
        response['Content-Disposition'] = f'attachment; filename="qrcode-{space.slug}.png"'
    return response

@login_required
def qr_code_poster(request, slug):
    """Affiche A6 prête à imprimer (comptoir, carte de visite, facture, emballage)."""
    space = get_object_or_404(Space, slug=slug, user=request.user)
    url = _get_collection_url(request, space)
    img = generate_qr_poster(space, url)
    response = HttpResponse(image_to_png_bytes(img).getvalue(), content_type="image/png")
    if request.GET.get('download'):
        response['Content-Disposition'] = f'attachment; filename="affiche-qrcode-{space.slug}.png"'
    return response

@xframe_options_exempt
def badge_embed(request, slug):
    """Badge de confiance intégrable (iframe), mis à jour automatiquement."""
    space = get_object_or_404(Space, slug=slug)
    avg_rating, testimonial_count = _get_space_stats(space)
    stars_percent = round(min(100, max(0, (avg_rating / 5) * 100)), 1) if testimonial_count else 0
    stars_percent_css = f"{stars_percent}"  # ex: "92.0" - jamais localisé (comma), utilisé tel quel dans le CSS
    avg_rating_display = f"{avg_rating:.1f}".replace('.', ',')

    domain = request.get_host()
    scheme = 'https' if request.is_secure() else 'http'
    profile_link = f"{scheme}://{domain}{reverse('widget_embed', args=[space.slug])}"

    return render(request, 'spaces/badge_embed.html', {
        'space': space,
        'avg_rating_display': avg_rating_display,
        'testimonial_count': testimonial_count,
        'stars_percent': stars_percent_css,
        'profile_link': profile_link,
    })

@login_required
def badge_image(request, slug):
    """Image PNG téléchargeable du badge de confiance (email, PDF, impression...)."""
    space = get_object_or_404(Space, slug=slug, user=request.user)
    avg_rating, testimonial_count = _get_space_stats(space)
    img = generate_badge_image(avg_rating, testimonial_count)
    response = HttpResponse(image_to_png_bytes(img).getvalue(), content_type="image/png")
    if request.GET.get('download'):
        response['Content-Disposition'] = f'attachment; filename="badge-confiance-{space.slug}.png"'
    return response

@login_required
def toggle_approval(request, testimonial_id):
    testimonial = get_object_or_404(Testimonial, id=testimonial_id, space__user=request.user)
    if request.method == 'POST':
        testimonial.is_approved = not testimonial.is_approved
        testimonial.save()
    return HttpResponseRedirect(reverse('space_detail', args=[testimonial.space.slug]))

@login_required
def delete_testimonial(request, testimonial_id):
    testimonial = get_object_or_404(Testimonial, id=testimonial_id, space__user=request.user)
    space_slug = testimonial.space.slug
    if request.method == 'POST':
        testimonial.delete()
    return HttpResponseRedirect(reverse('space_detail', args=[space_slug]))

def submit_testimonial(request, slug):
    space = get_object_or_404(Space, slug=slug)
    success = False
    
    if request.method == 'POST':
        form = TestimonialForm(request.POST, request.FILES)
        if form.is_valid():
            testimonial = form.save(commit=False)
            testimonial.space = space
            # Star rating default validation
            try:
                rating_val = int(request.POST.get('rating', 5))
                if rating_val in range(1, 6):
                    testimonial.rating = rating_val
            except ValueError:
                pass
            testimonial.save()
            success = True
    else:
        form = TestimonialForm()
        
    return render(request, 'spaces/submit_testimonial.html', {
        'space': space,
        'form': form,
        'success': success
    })

@xframe_options_exempt
def widget_embed(request, slug):
    space = get_object_or_404(Space, slug=slug)
    # Fetch only approved testimonials
    testimonials = space.testimonials.filter(is_approved=True).order_by('-created_at')
    return render(request, 'spaces/widget_embed.html', {
        'space': space,
        'testimonials': testimonials
    })
