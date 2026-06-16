<template>
    <div class="admin-panel">
  
      <aside class="sidebar">
        <div class="sidebar-logo">Админ-панель</div>
        <nav class="sidebar-nav">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            class="sidebar-item"
            :class="{ active: activeTab === tab.id }"
            @click="activeTab = tab.id"
          >
            <span class="sidebar-icon">{{ tab.icon }}</span>
            {{ tab.label }}
          </button>
        </nav>
      </aside>
  
      <main class="main-content">
  
        <section v-if="activeTab === 'stats'">
          <h1 class="page-title">Статистика</h1>
  
          <div v-if="statsLoading" class="loading">Загрузка...</div>
          <div v-else-if="stats">
            <div class="stats-grid">
              <div class="stat-card">
                <div class="stat-value">{{ stats.total_clients }}</div>
                <div class="stat-label">Клиентов</div>
              </div>
              <div class="stat-card">
                <div class="stat-value">{{ stats.total_trainers }}</div>
                <div class="stat-label">Тренеров</div>
              </div>
              <div class="stat-card accent">
                <div class="stat-value">{{ formatRevenue(stats.total_revenue) }}</div>
                <div class="stat-label">Выручка (активные записи)</div>
              </div>
            </div>
  
            <h2 class="section-title">Записи по типам тренировок</h2>
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr><th>Тип тренировки</th><th>Активных записей</th><th>Визуализация</th></tr>
                </thead>
                <tbody>
                  <tr v-for="item in stats.training_stats" :key="item.name">
                    <td>{{ item.name }}</td>
                    <td><span class="badge">{{ item.total_bookings }}</span></td>
                    <td><div class="bar-wrap"><div class="bar" :style="{ width: barWidth(item.total_bookings) + '%' }"></div></div></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>
  
        <!-- ТРЕНИРОВКИ -->
        <section v-if="activeTab === 'workouts'">
          <div class="page-header">
            <h1 class="page-title">Тренировки</h1>
            <button class="btn btn-primary" @click="openWorkoutModal()">+ Добавить</button>
          </div>
  
          <div v-if="workoutsLoading" class="loading">Загрузка...</div>
          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr><th>ID</th><th>Тип</th><th>Тренер</th><th>Дата и время</th><th>Длит.</th><th>Мест</th><th>Записей</th><th>Цена</th><th>Статус</th><th>Действия</th></tr>
              </thead>
              <tbody>
                <tr v-for="w in workouts" :key="w.id">
                  <td class="muted">#{{ w.id }}</td>
                  <td>{{ w.training_type_name }}</td>
                  <td>{{ w.trainer_name }}</td>
                  <td>{{ formatDate(w.datetime) }}</td>
                  <td>{{ w.duration_minutes }} мин</td>
                  <td>{{ w.max_capacity }}</td>
                  <td><span :class="w.is_full ? 'badge badge-red' : 'badge badge-green'">{{ w.current_bookings }}/{{ w.max_capacity }}</span></td>
                  <td>{{ w.price }} ₽</td>
                  <td><span v-if="w.is_completed" class="badge badge-gray">Проведена</span><span v-else class="badge badge-blue">Запланирована</span></td>
                  <td class="actions">
                    <button class="btn-icon" title="Редактировать" @click="openWorkoutModal(w)">✏️</button>
                    <button class="btn-icon btn-danger" title="Удалить" @click="deleteWorkout(w.id)">🗑️</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
  
        <section v-if="activeTab === 'bookings'">
          <h1 class="page-title">Все записи</h1>
          <div class="filters-row">
            <select v-model="bookingFilter" class="filter-select">
              <option value="">Все статусы</option>
              <option value="active">Активные</option>
              <option value="cancelled">Отменённые</option>
              <option value="completed">Завершённые</option>
            </select>
          </div>
          <div v-if="bookingsLoading" class="loading">Загрузка...</div>
          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr><th>ID</th><th>Клиент</th><th>Тренировка</th><th>Тренер</th><th>Дата тренировки</th><th>Цена</th><th>Статус</th><th>Действия</th></tr>
              </thead>
              <tbody>
                <tr v-for="b in filteredBookings" :key="b.id">
                  <td class="muted">#{{ b.id }}</td>
                  <td>{{ b.client_name }}</td>
                  <td>{{ b.workout_info.type }}</td>
                  <td>{{ b.workout_info.trainer }}</td>
                  <td>{{ b.workout_info.datetime }}</td>
                  <td>{{ b.workout_info.price }} ₽</td>
                  <td><span :class="statusBadge(b.status)">{{ statusLabel(b.status) }}</span></td>
                  <td class="actions">
                    <button v-if="b.status === 'active'" class="btn-sm btn-danger" @click="cancelBooking(b.id)">Отменить</button>
                  </td>
                </tr>
              </tbody>
            </table>
            <div v-if="filteredBookings.length === 0" class="empty">Записей не найдено</div>
          </div>
        </section>
  
        <section v-if="activeTab === 'users'">
          <div class="page-header">
            <h1 class="page-title">Пользователи</h1>
          </div>
          <div class="filters-row">
            <select v-model="userRoleFilter" class="filter-select">
              <option value="">Все роли</option>
              <option value="client">Клиенты</option>
              <option value="trainer">Тренеры</option>
              <option value="admin">Администраторы</option>
            </select>
          </div>
          <div v-if="usersLoading" class="loading">Загрузка...</div>
          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr><th>ID</th><th>Имя пользователя</th><th>Email</th><th>Телефон</th><th>Роль</th></tr>
              </thead>
              <tbody>
                <tr v-for="u in filteredUsers" :key="u.id">
                  <td class="muted">#{{ u.id }}</td>
                  <td>{{ u.username }}</td>
                  <td>{{ u.email }}</td>
                  <td>{{ u.phone || '—' }}</td>
                  <td><span :class="roleBadge(u.role)">{{ roleLabel(u.role) }}</span></td>
                </tr>
              </tbody>
            </table>
            <div v-if="filteredUsers.length === 0" class="empty">Пользователей не найдено</div>
          </div>
        </section>
  
      </main>
  
      <div v-if="workoutModal.open" class="modal-overlay" @click.self="closeWorkoutModal">
        <div class="modal">
          <div class="modal-header">
            <h2>{{ workoutModal.isEdit ? 'Редактировать тренировку' : 'Новая тренировка' }}</h2>
            <button class="modal-close" @click="closeWorkoutModal">✕</button>
          </div>
          <div class="modal-body">
            <div class="form-group">
              <label>Тип тренировки</label>
              <select v-model="workoutModal.form.training_type" class="form-control">
                <option v-for="t in trainingTypes" :key="t.id" :value="t.id">{{ t.name }} — {{ t.price }} ₽</option>
              </select>
            </div>
            <div class="form-group">
              <label>Тренер</label>
              <select v-model="workoutModal.form.trainer" class="form-control">
                <option v-for="t in trainers" :key="t.id" :value="t.id">{{ t.username }}</option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>Дата и время</label>
                <input type="datetime-local" v-model="workoutModal.form.datetime" class="form-control" />
              </div>
              <div class="form-group">
                <label>Длительность (мин)</label>
                <input type="number" v-model.number="workoutModal.form.duration_minutes" class="form-control" min="15" max="180" />
              </div>
            </div>
            <div class="form-group">
              <label>Максимум участников</label>
              <input type="number" v-model.number="workoutModal.form.max_capacity" class="form-control" min="1" max="50" />
            </div>
            <div v-if="workoutModal.error" class="error-msg">{{ workoutModal.error }}</div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="closeWorkoutModal">Отмена</button>
            <button class="btn btn-primary" :disabled="workoutModal.saving" @click="saveWorkout">
              {{ workoutModal.saving ? 'Сохраняем...' : (workoutModal.isEdit ? 'Сохранить' : 'Создать') }}
            </button>
          </div>
        </div>
      </div>
  
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, computed, onMounted } from 'vue';
  import api from '../services/api';
  
  // Типы
  interface Workout {
    id: number; training_type: number; training_type_name: string;
    trainer: number; trainer_name: string; datetime: string;
    duration_minutes: number; max_capacity: number; current_bookings: number;
    is_full: boolean; is_completed: boolean; price: string;
  }
  interface Booking { id: number; client_name: string; status: string; workout_info: any; }
  interface User { id: number; username: string; email: string; phone: string; role: string; }
  interface Stats { total_clients: number; total_trainers: number; total_revenue: number; training_stats: any[]; }
  
  // Табы
  const tabs = [
    { id: 'stats', icon: '📊', label: 'Статистика' },
    { id: 'workouts', icon: '🏋️', label: 'Тренировки' },
    { id: 'bookings', icon: '📋', label: 'Записи' },
    { id: 'users', icon: '👥', label: 'Пользователи' },
  ];
  const activeTab = ref('stats');
  
  // Состояние
  const stats = ref<Stats | null>(null);
  const statsLoading = ref(false);
  const workouts = ref<Workout[]>([]);
  const workoutsLoading = ref(false);
  const bookings = ref<Booking[]>([]);
  const bookingsLoading = ref(false);
  const bookingFilter = ref('');
  const users = ref<User[]>([]);
  const usersLoading = ref(false);
  const userRoleFilter = ref('');
  const trainingTypes = ref<{ id: number; name: string; price: string }[]>([]);
  const trainers = ref<{ id: number; username: string }[]>([]);
  
  // Загрузка данных
  const loadStats = async () => {
    statsLoading.value = true;
    try {
      const res = await api.get('/stats/summary/');
      stats.value = res.data;
    } catch (e) { console.error(e); }
    finally { statsLoading.value = false; }
  };
  
  const loadWorkouts = async () => {
    workoutsLoading.value = true;
    try {
      const res = await api.get('/workouts/');
      workouts.value = res.data;
    } catch (e) { console.error(e); }
    finally { workoutsLoading.value = false; }
  };
  
  const loadBookings = async () => {
    bookingsLoading.value = true;
    try {
      const res = await api.get('/bookings/');
      bookings.value = res.data;
    } catch (e) { console.error(e); }
    finally { bookingsLoading.value = false; }
  };
  
  const loadUsers = async () => {
    usersLoading.value = true;
    try {
      const res = await api.get('/users/');
      users.value = res.data;
      trainers.value = res.data.filter((u: User) => u.role === 'trainer');
    } catch (e) { console.error(e); }
    finally { usersLoading.value = false; }
  };
  
  const loadTrainingTypes = async () => {
    try {
      const res = await api.get('/workouts/');
      const uniqueTypes = new Map();
      res.data.forEach((w: Workout) => {
        if (!uniqueTypes.has(w.training_type)) {
          uniqueTypes.set(w.training_type, { id: w.training_type, name: w.training_type_name, price: w.price });
        }
      });
      trainingTypes.value = Array.from(uniqueTypes.values());
    } catch (e) { console.error(e); }
  };
  
  onMounted(() => {
    loadStats();
    loadWorkouts();
    loadBookings();
    loadUsers();
    loadTrainingTypes();
  });
  
  // Фильтры
  const filteredBookings = computed(() =>
    bookingFilter.value ? bookings.value.filter(b => b.status === bookingFilter.value) : bookings.value
  );
  const filteredUsers = computed(() =>
    userRoleFilter.value ? users.value.filter(u => u.role === userRoleFilter.value) : users.value
  );
  
  // Удаление тренировки
  const deleteWorkout = async (id: number) => {
    if (!confirm('Удалить тренировку?')) return;
    try {
      await api.delete(`/workouts/${id}/`);
      workouts.value = workouts.value.filter(w => w.id !== id);
      loadStats();
    } catch (e) { alert('Ошибка при удалении'); }
  };
  
  // Отмена записи
  const cancelBooking = async (id: number) => {
    if (!confirm('Отменить запись?')) return;
    try {
      await api.post(`/bookings/${id}/cancel/`);
      const b = bookings.value.find(b => b.id === id);
      if (b) b.status = 'cancelled';
    } catch (e) { alert('Ошибка при отмене'); }
  };
  
  // Модалка тренировки
  const workoutModal = ref({
    open: false, isEdit: false, editId: null as number | null,
    saving: false, error: '',
    form: { training_type: null, trainer: null, datetime: '', duration_minutes: 60, max_capacity: 10 }
  });
  
  const openWorkoutModal = (workout?: Workout) => {
    workoutModal.value.error = '';
    if (workout) {
      workoutModal.value.isEdit = true;
      workoutModal.value.editId = workout.id;
      workoutModal.value.form = {
        training_type: workout.training_type,
        trainer: workout.trainer,
        datetime: workout.datetime.slice(0, 16),
        duration_minutes: workout.duration_minutes,
        max_capacity: workout.max_capacity,
      };
    } else {
      workoutModal.value.isEdit = false;
      workoutModal.value.editId = null;
      workoutModal.value.form = {
        training_type: trainingTypes.value[0]?.id ?? null,
        trainer: trainers.value[0]?.id ?? null,
        datetime: '',
        duration_minutes: 60,
        max_capacity: 10,
      };
    }
    workoutModal.value.open = true;
  };
  
  const closeWorkoutModal = () => { workoutModal.value.open = false; };
  
  const saveWorkout = async () => {
    const f = workoutModal.value.form;
    if (!f.training_type || !f.trainer || !f.datetime) {
      workoutModal.value.error = 'Заполните все обязательные поля';
      return;
    }
    workoutModal.value.saving = true;
    try {
      const payload = {
        training_type: f.training_type,
        trainer: f.trainer,
        datetime: new Date(f.datetime).toISOString(),
        duration_minutes: f.duration_minutes,
        max_capacity: f.max_capacity,
      };
      if (workoutModal.value.isEdit && workoutModal.value.editId) {
        const res = await api.patch(`/workouts/${workoutModal.value.editId}/`, payload);
        const idx = workouts.value.findIndex(w => w.id === workoutModal.value.editId);
        if (idx !== -1) workouts.value[idx] = res.data;
      } else {
        const res = await api.post('/workouts/', payload);
        workouts.value.unshift(res.data);
      }
      closeWorkoutModal();
      loadStats();
    } catch (e: any) {
      workoutModal.value.error = e.response?.data?.detail || 'Ошибка сервера';
    } finally {
      workoutModal.value.saving = false;
    }
  };
  
  const formatDate = (dt: string) => new Date(dt).toLocaleString('ru-RU');
  const formatRevenue = (v: number) => new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(v);
  const maxBookings = computed(() => Math.max(1, ...((stats.value?.training_stats ?? []).map(s => s.total_bookings))));
  const barWidth = (v: number) => Math.round((v / maxBookings.value) * 100);
  const statusLabel = (s: string) => ({ active: 'Активна', cancelled: 'Отменена', completed: 'Завершена' }[s] ?? s);
  const statusBadge = (s: string) => ({ active: 'badge badge-green', cancelled: 'badge badge-red', completed: 'badge badge-gray' }[s] ?? 'badge');
  const roleLabel = (r: string) => ({ admin: 'Администратор', trainer: 'Тренер', client: 'Клиент' }[r] ?? r);
  const roleBadge = (r: string) => ({ admin: 'badge badge-purple', trainer: 'badge badge-blue', client: 'badge badge-green' }[r] ?? 'badge');
  </script>
  
  <style scoped>
  .admin-panel {
    display: flex;
    min-height: calc(100vh - 60px);
    background: #f0f2f5;
    font-family: 'Inter', 'Segoe UI', sans-serif;
  }
   
  .sidebar {
    width: 220px;
    min-height: 100%;
    background: #1a1f2e;
    padding: 24px 0;
    flex-shrink: 0;
  }
   
  .sidebar-logo {
    color: #fff;
    font-weight: 700;
    font-size: 14px;
    padding: 0 20px 24px;
    border-bottom: 1px solid rgba(255,255,255,.1);
    margin-bottom: 12px;
  }
   
  .sidebar-nav {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
   
  .sidebar-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 11px 20px;
    background: none;
    border: none;
    color: #9aa0b0;
    font-size: 14px;
    cursor: pointer;
    text-align: left;
    transition: background .15s, color .15s;
    border-radius: 0;
  }
  .sidebar-item:hover { background: rgba(255,255,255,.06); color: #fff; }
  .sidebar-item.active { background: #2563eb; color: #fff; }
   
  .sidebar-icon { font-size: 16px; }
   
  /* ── Main ── */
  .main-content {
    flex: 1;
    padding: 32px;
    overflow-x: auto;
  }
   
  .page-title {
    font-size: 22px;
    font-weight: 700;
    color: #1a1f2e;
    margin: 0 0 24px;
  }
   
  .page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
  }
  .page-header .page-title { margin: 0; }
   
  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: #1a1f2e;
    margin: 32px 0 12px;
  }
   
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 8px;
  }
   
  .stat-card {
    background: #fff;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 1px 4px rgba(0,0,0,.06);
  }
  .stat-card.accent { background: #2563eb; }
  .stat-card.accent .stat-value,
  .stat-card.accent .stat-label { color: #fff; }
   
  .stat-value { font-size: 32px; font-weight: 700; color: #1a1f2e; }
  .stat-label { font-size: 13px; color: #6b7280; margin-top: 4px; }
   
  .bar-wrap { width: 160px; height: 10px; background: #e5e7eb; border-radius: 5px; overflow: hidden; }
  .bar { height: 100%; background: #2563eb; border-radius: 5px; transition: width .4s; }
   
  .table-wrap {
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 1px 4px rgba(0,0,0,.06);
    overflow: auto;
  }
   
  .data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
  }
   
  .data-table th {
    background: #f8f9fa;
    color: #6b7280;
    font-weight: 600;
    text-align: left;
    padding: 12px 16px;
    border-bottom: 1px solid #e5e7eb;
    white-space: nowrap;
  }
   
  .data-table td {
    padding: 11px 16px;
    border-bottom: 1px solid #f3f4f6;
    color: #374151;
    vertical-align: middle;
  }
   
  .data-table tr:last-child td { border-bottom: none; }
  .data-table tr:hover td { background: #fafbff; }
   
  .muted { color: #9ca3af !important; }
   
  .badge {
    display: inline-block;
    padding: 3px 9px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    background: #e5e7eb;
    color: #374151;
  }
  .badge-green  { background: #dcfce7; color: #166534; }
  .badge-red    { background: #fee2e2; color: #991b1b; }
  .badge-blue   { background: #dbeafe; color: #1e40af; }
  .badge-gray   { background: #e5e7eb; color: #6b7280; }
  .badge-purple { background: #ede9fe; color: #5b21b6; }
   
  .actions { display: flex; gap: 6px; }
   
  .btn-icon {
    background: none;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 5px 8px;
    cursor: pointer;
    font-size: 14px;
    transition: background .15s;
  }
  .btn-icon:hover { background: #f3f4f6; }
  .btn-icon.btn-danger:hover { background: #fee2e2; border-color: #fca5a5; }
   
  .btn-sm {
    padding: 4px 10px;
    border-radius: 6px;
    border: none;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-sm.btn-danger { background: #fee2e2; color: #991b1b; }
  .btn-sm.btn-danger:hover { background: #fca5a5; }
   
  .filters-row { margin-bottom: 16px; }
   
  .filter-select {
    padding: 8px 12px;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    font-size: 13px;
    background: #fff;
    color: #374151;
    cursor: pointer;
  }
   
  .btn {
    padding: 9px 18px;
    border-radius: 8px;
    border: none;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity .15s;
  }
  .btn:disabled { opacity: .5; cursor: not-allowed; }
  .btn-primary { background: #2563eb; color: #fff; }
  .btn-primary:hover:not(:disabled) { background: #1d4ed8; }
  .btn-secondary { background: #f3f4f6; color: #374151; }
  .btn-secondary:hover { background: #e5e7eb; }
   
  .modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,.45);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
  }
   
  .modal {
    background: #fff;
    border-radius: 14px;
    width: 480px;
    max-width: 95vw;
    box-shadow: 0 20px 60px rgba(0,0,0,.2);
  }
   
  .modal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px 24px 16px;
    border-bottom: 1px solid #e5e7eb;
  }
  .modal-header h2 { font-size: 17px; font-weight: 700; color: #1a1f2e; margin: 0; }
   
  .modal-close {
    background: none;
    border: none;
    font-size: 18px;
    cursor: pointer;
    color: #9ca3af;
    padding: 2px 6px;
    border-radius: 4px;
  }
  .modal-close:hover { background: #f3f4f6; color: #374151; }
   
  .modal-body { padding: 20px 24px; display: flex; flex-direction: column; gap: 16px; }
  .modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 16px 24px 20px;
    border-top: 1px solid #e5e7eb;
  }
   
  .form-group { display: flex; flex-direction: column; gap: 6px; }
  .form-group label { font-size: 13px; font-weight: 600; color: #374151; }
   
  .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
   
  .form-control {
    padding: 9px 12px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 14px;
    color: #1a1f2e;
    background: #fff;
    transition: border-color .15s;
  }
  .form-control:focus { outline: none; border-color: #2563eb; }
   
  .loading { padding: 40px; text-align: center; color: #9ca3af; font-size: 14px; }
  .empty   { padding: 32px; text-align: center; color: #9ca3af; font-size: 14px; }
  .error-msg { color: #dc2626; font-size: 13px; background: #fee2e2; padding: 10px 14px; border-radius: 8px; }
  </style>