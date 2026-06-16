<template>
  <div>
    <section class="hero">
      <div class="container">
        <div class="hero-content">
          <h1 class="hero-title">Фитнес-студия</h1>
          <p class="hero-subtitle">Достигайте своих целей с лучшими тренерами</p>
          <div class="hero-buttons">
            <router-link to="/workouts" class="btn btn-primary btn-large">
              Записаться на тренировку
            </router-link>
            <router-link to="/register" class="btn btn-outline btn-large">
              Начать заниматься
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <section class="features">
      <div class="container">
        <h2 class="section-title">Почему выбирают нас</h2>
        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">Профессиональные тренеры</div>
            <p>Сертифицированные инструкторы с многолетним опытом</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">Удобное расписание</div>
            <p>Тренировки утром, днем и вечером, 7 дней в неделю</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">Современное оборудование</div>
            <p>Все необходимое для эффективных тренировок</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">Групповые занятия</div>
            <p>Йога, пилатес, кроссфит, танцы и бокс</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Тренеры -->
    <section class="trainers">
      <div class="container">
        <h2 class="section-title">Наши тренеры</h2>
        <div class="trainers-grid">
          <div class="trainer-card" v-for="trainer in trainers" :key="trainer.id">
            <div class="trainer-avatar">{{ trainer.avatar }}</div>
            <h3 class="trainer-name">{{ trainer.name }}</h3>
            <p class="trainer-specialization">{{ trainer.specialization }}</p>
            <p class="trainer-bio">{{ trainer.bio }}</p>
            <div class="trainer-stats">
              <span>{{ trainer.experience }} лет опыта</span>
              <span>{{ trainer.lessons }}+ занятий</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="schedule-preview">
      <div class="container">
        <h2 class="section-title">Расписание тренировок</h2>
        <div class="schedule-grid">
          <div class="schedule-day" v-for="day in schedule" :key="day.name">
            <h3>{{ day.name }}</h3>
            <div class="schedule-item" v-for="item in day.items" :key="item.time">
              <span class="schedule-time">{{ item.time }}</span>
              <span class="schedule-type">{{ item.type }}</span>
              <span class="schedule-trainer">{{ item.trainer }}</span>
            </div>
          </div>
        </div>
        <div class="text-center">
          <router-link to="/workouts" class="btn btn-primary">Смотреть полное расписание</router-link>
        </div>
      </div>
    </section>

    <section class="faq">
      <div class="container">
        <h2 class="section-title">Часто задаваемые вопросы</h2>
        <div class="faq-grid">
          <div 
            v-for="(item, index) in faqItems" 
            :key="index" 
            class="faq-item"
            :class="{ active: activeFaq === index }"
            @click="toggleFaq(index)">
            <div class="faq-question">
              <h3>{{ item.question }}</h3>
              <span class="faq-icon">{{ activeFaq === index ? '−' : '+' }}</span>
            </div>
            <div class="faq-answer" v-show="activeFaq === index">
              <p>{{ item.answer }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <footer class="footer">
      <div class="container">
        <div class="footer-grid">
          <div class="footer-col">
            <h3 class="footer-logo">Фитнес-студия</h3>
            <p>Твой путь к здоровому телу и сильному духу</p>
          </div>
          
          <div class="footer-col">
            <h4>Контакты</h4>
            <p>г. Москва, ул. Тверская, 15</p>
            <p>+7 (495) 123-45-67</p>
            <p>info@fitness-studio.ru</p>
          </div>
          
          <div class="footer-col">
            <h4>Режим работы</h4>
            <p>Пн-Пт: 08:00 - 23:00</p>
            <p>Сб-Вс: 09:00 - 21:00</p>
          </div>
          
          <div class="footer-col">
            <h4>Соцсети</h4>
            <div class="social-links">
              <a href="#" class="social-link">Telegram</a>
              <a href="#" class="social-link">Instagram</a>
              <a href="#" class="social-link">VK</a>
            </div>
          </div>
        </div>
        
        <div class="footer-bottom">
          <p>© 2025 Фитнес-студия. Все права защищены.</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const trainers = ref([
  {
    id: 1,
    name: 'Анна Иванова',
    specialization: 'Йога и Пилатес',
    bio: 'Сертифицированный инструктор по йоге и пилатесу. Поможет найти гармонию тела и духа.',
    avatar: 'АИ',
    experience: 8,
    lessons: 1200
  },
  {
    id: 2,
    name: 'Дмитрий Соколов',
    specialization: 'Кроссфит и Силовые',
    bio: 'Мастер спорта по пауэрлифтингу. Поможет достичь новых результатов.',
    avatar: 'ДС',
    experience: 10,
    lessons: 2500
  },
  {
    id: 3,
    name: 'Елена Петрова',
    specialization: 'Танцы и Зумба',
    bio: 'Хореограф с 15-летним стажем. Зарядит энергией и хорошим настроением.',
    avatar: 'ЕП',
    experience: 15,
    lessons: 3000
  },
  {
    id: 4,
    name: 'Михаил Волков',
    specialization: 'Бокс и Единоборства',
    bio: 'Кандидат в мастера спорта по боксу. Научит защищать себя.',
    avatar: 'МВ',
    experience: 12,
    lessons: 1800
  }
]);

const schedule = ref([
  {
    name: 'Понедельник',
    items: [
      { time: '09:00', type: 'Йога', trainer: 'Анна И.' },
      { time: '11:00', type: 'Пилатес', trainer: 'Анна И.' },
      { time: '18:00', type: 'Кроссфит', trainer: 'Дмитрий С.' },
      { time: '20:00', type: 'Танцы', trainer: 'Елена П.' }
    ]
  },
  {
    name: 'Среда',
    items: [
      { time: '10:00', type: 'Пилатес', trainer: 'Анна И.' },
      { time: '17:00', type: 'Бокс', trainer: 'Михаил В.' },
      { time: '19:00', type: 'Кроссфит', trainer: 'Дмитрий С.' },
      { time: '21:00', type: 'Танцы', trainer: 'Елена П.' }
    ]
  },
  {
    name: 'Пятница',
    items: [
      { time: '09:00', type: 'Йога', trainer: 'Анна И.' },
      { time: '16:00', type: 'Танцы', trainer: 'Елена П.' },
      { time: '18:00', type: 'Бокс', trainer: 'Михаил В.' },
      { time: '20:00', type: 'Кроссфит', trainer: 'Дмитрий С.' }
    ]
  }
]);

const faqItems = ref([
  {
    question: 'Нужна ли предварительная запись на тренировку?',
    answer: 'Да, для всех тренировок требуется предварительная запись через сайт или по телефону. Это помогает нам контролировать количество участников и качество занятий.'
  },
  {
    question: 'Можно ли отменить запись?',
    answer: 'Да, отменить запись можно не позднее чем за 2 часа до начала тренировки через личный кабинет.'
  },
  {
    question: 'Есть ли пробное занятие?',
    answer: 'Да, мы предоставляем бесплатное пробное занятие для новых клиентов.'
  },
  {
    question: 'Нужно ли покупать форму для тренировок?',
    answer: 'У нас есть все необходимое оборудование. Вам нужна только удобная спортивная форма.'
  },
  {
    question: 'Как оплатить абонемент?',
    answer: 'Оплатить можно на сайте банковской картой, а также наличными в студии.'
  }
]);

const activeFaq = ref<number | null>(null);

const toggleFaq = (index: number) => {
  if (activeFaq.value === index) {
    activeFaq.value = null;
  } else {
    activeFaq.value = index;
  }
};
</script>

<style scoped>
.hero {
  background: linear-gradient(135deg, #1e3a5f 0%, #0d2b42 100%);
  color: white;
  padding: 80px 0;
  text-align: center;
  border-radius: 0 0 30px 30px;
}

.hero-title {
  font-size: 48px;
  margin-bottom: 20px;
}

.hero-subtitle {
  font-size: 20px;
  margin-bottom: 30px;
  opacity: 0.9;
}

.hero-buttons {
  display: flex;
  gap: 20px;
  justify-content: center;
}

.btn-large {
  padding: 14px 32px;
  font-size: 16px;
}

.btn-outline {
  background: transparent;
  border: 2px solid white;
  color: white;
}

.btn-outline:hover {
  background: white;
  color: #1e3a5f;
}

/* Секции */
.section-title {
  font-size: 32px;
  text-align: center;
  margin-bottom: 48px;
  color: #1e293b;
}

.features {
  padding: 60px 0;
  background: #f8fafc;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 30px;
}

.feature-card {
  background: white;
  padding: 30px;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 20px;
  font-weight: bold;
  color: #1e3a5f;
  margin-bottom: 15px;
}

.feature-card h3 {
  font-size: 18px;
  margin-bottom: 12px;
  color: #1e293b;
}

.feature-card p {
  color: #64748b;
  line-height: 1.5;
}

/* Тренеры */
.trainers {
  padding: 60px 0;
  background: white;
}

.trainers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 30px;
}

.trainer-card {
  background: #f8fafc;
  border-radius: 16px;
  padding: 30px;
  text-align: center;
  transition: transform 0.3s ease;
}

.trainer-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.trainer-avatar {
  width: 100px;
  height: 100px;
  background: #1e3a5f;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  font-weight: bold;
  margin: 0 auto 20px;
}

.trainer-name {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 8px;
  color: #1e293b;
}

.trainer-specialization {
  color: #1e3a5f;
  font-weight: 500;
  margin-bottom: 12px;
}

.trainer-bio {
  color: #64748b;
  font-size: 14px;
  margin-bottom: 16px;
  line-height: 1.5;
}

.trainer-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  font-size: 12px;
  color: #64748b;
  padding-top: 16px;
  border-top: 1px solid #e2e8f0;
}

/* Расписание */
.schedule-preview {
  padding: 60px 0;
  background: #f8fafc;
}

.schedule-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 30px;
  margin-bottom: 40px;
}

.schedule-day {
  background: white;
  border-radius: 16px;
  padding: 20px;
}

.schedule-day h3 {
  font-size: 20px;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid #1e3a5f;
  color: #1e293b;
}

.schedule-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #e2e8f0;
}

.schedule-time {
  font-weight: bold;
  color: #1e3a5f;
}

.schedule-type {
  color: #1e293b;
}

.schedule-trainer {
  color: #64748b;
  font-size: 12px;
}

.text-center {
  text-align: center;
}

/* FAQ */
.faq {
  padding: 60px 0;
  background: white;
}

.faq-grid {
  max-width: 800px;
  margin: 0 auto;
}

.faq-item {
  background: #f8fafc;
  margin-bottom: 16px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.faq-item:hover {
  background: #f1f5f9;
}

.faq-question {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
}

.faq-question h3 {
  font-size: 16px;
  color: #1e293b;
  margin: 0;
}

.faq-icon {
  font-size: 24px;
  color: #1e3a5f;
  font-weight: bold;
}

.faq-answer {
  padding: 0 20px 20px 20px;
  color: #64748b;
  line-height: 1.6;
  border-top: 1px solid #e2e8f0;
}

/* Футер */
.footer {
  background: #1e293b;
  color: white;
  padding: 60px 0 20px;
}

.footer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 40px;
  margin-bottom: 40px;
}

.footer-logo {
  font-size: 24px;
  margin-bottom: 16px;
}

.footer-col h4 {
  font-size: 18px;
  margin-bottom: 20px;
  color: #cbd5e1;
}

.footer-col p {
  color: #94a3b8;
  margin-bottom: 8px;
  line-height: 1.6;
}

.social-links {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.social-link {
  color: #94a3b8;
  text-decoration: none;
  transition: color 0.3s ease;
}

.social-link:hover {
  color: white;
}

.footer-bottom {
  text-align: center;
  padding-top: 20px;
  border-top: 1px solid #334155;
  color: #64748b;
  font-size: 14px;
}
</style>