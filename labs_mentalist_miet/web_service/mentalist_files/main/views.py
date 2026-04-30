from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import UserProfile
from django.contrib.auth.hashers import check_password, make_password
import requests

def index(request):
    return render(request, 'index.html')


def cases(request):
    return render(request, 'news.html')


def academy(request):
    if not request.session.get('agent_authorized'):
        return render(request, 'academy_locked.html')
    return render(request, 'matches.html')


def news(request):
    return cases(request)


def operations(request):
    return academy(request)


def matches(request):
    return academy(request)


def register(request):
    return render(request, 'register.html')


def login_page(request):
    return render(request, 'login.html')


@require_http_methods(["GET", "POST"])
def logout_page(request):
    request.session.pop('agent_authorized', None)
    request.session.pop('agent_username', None)
    return render(request, 'academy_locked.html')


def feedback(request):
    return render(request, 'feedback.html')

def comments_page(request):
    return render(request, 'comments.html')

@csrf_exempt
@require_http_methods(["POST"])
def api_register(request):
    try:
        data = json.loads(request.body)

        username = data.get('username', '').strip()
        password = data.get('password', '')
        firstname = data.get('firstname', '').strip()
        lastname = data.get('lastname', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()

        if not username or not password or not firstname or not lastname:
            return JsonResponse({
                'success': False,
                'message': 'Заполните все обязательные поля'
            }, status=400)

        if UserProfile.objects.filter(username=username).exists():
            return JsonResponse({
                'success': False,
                'message': 'Пользователь с таким логином уже существует'
            }, status=400)

        #хэширование пароля
        UserProfile.objects.create(
            username=username,
            password=make_password(password),
            firstname=firstname,
            lastname=lastname,
            email=email if email else None,
            phone=phone if phone else None
        )

        request.session['agent_authorized'] = True
        request.session['agent_username'] = username

        return JsonResponse({
            'success': True,
            'message': f'Регистрация прошла успешно. Добро пожаловать, {firstname}!',
            'redirect_url': '/academy/'
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат данных'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def api_login(request):
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not username or not password:
            return JsonResponse({
                'success': False,
                'message': 'Введите логин и пароль'
            }, status=400)

        user = UserProfile.objects.filter(username=username).first()
        if not user or not check_password(password, user.password):
            return JsonResponse({
                'success': False,
                'message': 'Неверный логин или пароль'
            }, status=401)

        request.session['agent_authorized'] = True
        request.session['agent_username'] = username

        return JsonResponse({
            'success': True,
            'message': f'С возвращением, {user.firstname}. Доступ открыт.',
            'redirect_url': '/academy/'
        })
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат данных'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def api_feedback(request):
    try:
        data = json.loads(request.body)
        
        # Отправляем запрос к микросервису notification
        response = requests.post('http://notification:8002/notifications', json=data, timeout=5)
        
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse(response.json(), status=response.status_code)
            
    except requests.exceptions.RequestException as e:
        return JsonResponse({'success': False, 'message': 'Сервис уведомлений недоступен'}, status=503)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Неверный формат данных'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Ошибка: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def api_comments(request):
    try:
        response = requests.get('http://comments:8001/comments', timeout=5)
        if response.status_code == 200:
            return JsonResponse({'success': True, 'comments': response.json()})
        else:
            return JsonResponse({'success': False, 'message': 'Ошибка получения комментариев'}, status=response.status_code)
    except requests.exceptions.RequestException:
        return JsonResponse({'success': False, 'message': 'Сервис комментариев недоступен'}, status=503)


@csrf_exempt
@require_http_methods(["POST"])
def api_add_comment(request):
    try:
        data = json.loads(request.body)
        
        response = requests.post('http://comments:8001/comments', json=data, timeout=5)
        
        if response.status_code == 200:
            return JsonResponse({
                'success': True,
                'comment': response.json()
            })
        else:
            return JsonResponse(response.json(), status=response.status_code)
            
    except requests.exceptions.RequestException:
        return JsonResponse({'success': False, 'message': 'Сервис комментариев недоступен'}, status=503)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Неверный формат данных'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)