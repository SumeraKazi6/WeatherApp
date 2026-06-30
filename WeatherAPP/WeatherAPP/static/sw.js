// Service Worker for Push Notifications
const CACHE_NAME = 'weather-app-v1';
const urlsToCache = [
    '/',
    '/static/weather-icon.png'
];

// Install event
self.addEventListener('install', function(event) {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function(cache) {
                return cache.addAll(urlsToCache);
            })
    );
});

// Fetch event
self.addEventListener('fetch', function(event) {
    event.respondWith(
        caches.match(event.request)
            .then(function(response) {
                if (response) {
                    return response;
                }
                return fetch(event.request);
            }
        )
    );
});

// Push event
self.addEventListener('push', function(event) {
    const options = {
        body: 'You have a new weather alert!',
        icon: '/static/weather-icon.png',
        badge: '/static/weather-icon.png',
        vibrate: [100, 50, 100],
        data: {
            dateOfArrival: Date.now(),
            primaryKey: 1
        },
        actions: [
            {
                action: 'explore',
                title: 'View Weather',
                icon: '/static/weather-icon.png'
            },
            {
                action: 'close',
                title: 'Close',
                icon: '/static/weather-icon.png'
            }
        ]
    };

    if (event.data) {
        const data = event.data.json();
        options.body = data.body || options.body;
        options.title = data.title || 'Weather Alert';
        options.data = data.data || options.data;
    }

    event.waitUntil(
        self.registration.showNotification(options.title || 'Weather Alert', options)
    );
});

// Notification click event
self.addEventListener('notificationclick', function(event) {
    event.notification.close();

    if (event.action === 'explore') {
        event.waitUntil(
            clients.openWindow('/')
        );
    } else if (event.action === 'close') {
        // Just close the notification
        return;
    } else {
        // Default action - open the app
        event.waitUntil(
            clients.openWindow('/')
        );
    }
});
