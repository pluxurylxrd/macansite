$(function() {
    $('.reaction-btn').click(function(e) {
        e.preventDefault();
        
        var btn = $(this);
        var emoji = btn.data('emoji');
        
        var container = btn.closest('[data-post-id]');
        var postId = container.data('post-id');
        
        if (!postId) {
            alert('Ошибка: не найден ID поста');
            return;
        }
        
        $.ajax({
            url: '/post/reaction/' + postId,
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({emoji: emoji}),
            success: function(data) {
                // Сбрасываем все счетчики и активные состояния
                container.find('.reaction-btn .count').text('0');
                container.find('.reaction-btn').removeClass('active');
                
                // Обновляем счетчики
                $.each(data.reactions, function(e, count) {
                    container.find('.reaction-btn[data-emoji="' + e + '"] .count').text(count);
                });
                
                // Устанавливаем активную реакцию пользователя
                if (data.user_reaction) {
                    container.find('.reaction-btn[data-emoji="' + data.user_reaction + '"]').addClass('active');
                }
            },
            error: function() {
                alert('Ошибка при отправке реакции');
            }
        });
    });
    
    // Анимация для кнопки молитвы
    $('#pray-btn').click(function() {
        $.post('/pray/click', function(data) {
            $('#pray-count').text(data.user_count);
            var btn = $('#pray-btn');
            btn.css('animation', 'heartbeat 1s');
            setTimeout(() => btn.css('animation', ''), 1000);
        });
    });
});