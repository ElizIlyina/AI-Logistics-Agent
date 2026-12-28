
import { useCallback, useEffect, useState } from 'react'
import Orders from './pages/Orders'
import Inventory from './pages/Inventory'
import Replenishment from './pages/Replenishment'
import Warehouses from './pages/Warehouses'
import Forecast from './pages/Forecast'
import Delivery from './pages/Delivery'
import Risks from './pages/Risks'
import Assistant from './pages/Assistant'
import './pages/OperationalPages.css'
import {
  Activity,
  AlertTriangle,
  Boxes,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  Clock3,
  LayoutDashboard,
  Package,
  RefreshCw,
  ShoppingCart,
  Truck,
  Warehouse,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import './App.css'

type DirectorMetrics = {
  total_orders: number
  active_orders: number
  delivered_orders: number
  cancelled_orders: number
  incident_orders: number
  total_inventory_products: number
  physical_stock: number
  reserved_stock: number
  available_stock: number
  low_stock_products: number
  total_risks: number
  high_risks: number
  medium_risks: number
  forecast_products: number
  forecast_7_days_units: number
  products_to_replenish: number
  total_replenishment_quantity: number
  total_warehouses: number
  overdue_orders: number
  at_risk_orders: number
  on_time_delivery_rate: number
}

type MarketplaceMetrics = {
  marketplace: string
  total_orders: number
  active_orders: number
  delivered_orders: number
  inventory_products: number
  available_stock: number
  low_stock_products: number
  forecast_7_days_units: number
  products_to_replenish: number
  overdue_orders: number
  at_risk_orders: number
  on_time_delivery_rate: number
}

type Recommendation = {
  recommendation_id: string
  category: string
  priority: string
  title: string
  description: string
  suggested_action: string
  marketplace?: string | null
  affected_skus: string[]
  affected_orders: string[]
  requires_approval: boolean
  rationale: string
}

type DirectorDecision = {
  recommendation_id: string
  action: 'APPROVED' | 'REJECTED'
  comment?: string | null
  decided_at: string
  decision_mode?: string
}

type DirectorDecisionList = {
  total: number
  decisions: DirectorDecision[]
}

type Overview = {
  generated_at: string
  overall_status: 'HEALTHY' | 'WARNING' | 'CRITICAL'
  executive_summary: string
  metrics: DirectorMetrics
  marketplaces: MarketplaceMetrics[]
  recommendations: Recommendation[]
  total_recommendations: number
  high_priority_recommendations: number
  medium_priority_recommendations: number
  low_priority_recommendations: number
  decision_mode: string
}


type Language = 'ru' | 'en' | 'ar'

const translations: Record<Language, Record<string, string>> = {
  ru: {
    'Обзор':'Обзор','AI Assistant':'AI Assistant','Заказы':'Заказы','Запасы':'Запасы','Склады':'Склады','Прогноз спроса':'Прогноз спроса','Пополнение':'Пополнение','Доставка и SLA':'Доставка и SLA','Управление рисками':'Управление рисками',
    'Панель управления':'Панель управления','Обновить':'Обновить','Язык интерфейса':'Язык интерфейса','Система работает нормально':'Система работает нормально','Требуется внимание':'Требуется внимание','Критическое состояние':'Критическое состояние',
    'Ключевые показатели':'Ключевые показатели','Операционная аналитика':'Операционная аналитика','Маркетплейсы':'Маркетплейсы','Рекомендации AI Director':'Рекомендации AI Director','Общий статус':'Общий статус','Всего заказов':'Всего заказов','Доступный остаток':'Доступный остаток','Всего рисков':'Всего рисков','Доставка вовремя':'Доставка вовремя','Структура заказов':'Структура заказов','Складские запасы':'Складские запасы','Доступно':'Доступно','В резерве':'В резерве','Высокий приоритет':'Высокий приоритет','Средний приоритет':'Средний приоритет','Низкий приоритет':'Низкий приоритет',
    'EXECUTIVE OVERVIEW':'EXECUTIVE OVERVIEW','Добро пожаловать в AI Logistics Director':'Добро пожаловать в AI Logistics Director','Единый центр контроля логистики Ozon и Wildberries. Мониторинг, аналитика и рекомендации в реальном времени относительно доступности backend-данных.':'Единый центр контроля логистики Ozon и Wildberries. Мониторинг, аналитика и рекомендации на основе доступных данных.','Текущая операционная картина':'Текущая операционная картина','API connected':'API подключён','активных':'активных','высокого приоритета':'высокого приоритета','просроченных заказов':'просроченных заказов','Заказы и складские запасы':'Заказы и складские запасы','Распределение по статусам':'Распределение по статусам','Доступный остаток и резерв':'Доступный остаток и резерв','Всего физически:':'Всего физически:','Сравнение операционных показателей':'Сравнение операционных показателей','Marketplace operations':'Операции маркетплейса','Активные':'Активные','Просроченные':'Просроченные','Вовремя доставлено':'Вовремя доставлено','Требуют пополнения':'Требуют пополнения','Приоритетные действия на основе анализа данных':'Приоритетные действия на основе анализа данных','рекомендаций':'рекомендаций','Новых рекомендаций нет':'Новых рекомендаций нет','AI Director не обнаружил действий, требующих внимания':'AI Director не обнаружил действий, требующих внимания','Рекомендуемое действие:':'Рекомендуемое действие:','Требуется подтверждение человека':'Требуется подтверждение человека','Решение: одобрено':'Решение: одобрено','Решение: отклонено':'Решение: отклонено','Комментарий руководителя:':'Комментарий руководителя:','Комментарий руководителя (необязательно)':'Комментарий руководителя (необязательно)','Укажите причину или дополнительные пояснения...':'Укажите причину или дополнительные пояснения...','Сохранение...':'Сохранение...','Одобрить':'Одобрить','Отклонить':'Отклонить','EXECUTIVE SUMMARY':'EXECUTIVE SUMMARY','Не удалось получить данные':'Не удалось получить данные','Проверь, что backend запущен и доступен по адресу':'Проверь, что backend запущен и доступен по адресу','Повторить':'Повторить','Загружаем данные логистической системы...':'Загружаем данные логистической системы...','Подключаемся к AI Logistics Director API':'Подключаемся к AI Logistics Director API','AI decision mode':'Режим принятия решений AI','Раздел будет подключён':'Раздел будет подключён','Последнее обновление:':'Последнее обновление:','Ожидание данных':'Ожидание данных',
  },
  en: {
    'Обзор':'Overview','AI Assistant':'AI Assistant','Заказы':'Orders','Запасы':'Inventory','Склады':'Warehouses','Прогноз спроса':'Demand Forecast','Пополнение':'Replenishment','Доставка и SLA':'Delivery & SLA','Управление рисками':'Risk Management',
    'Панель управления':'Dashboard','Обновить':'Refresh','Язык интерфейса':'Interface language','Система работает нормально':'System is operating normally','Требуется внимание':'Attention required','Критическое состояние':'Critical status',
    'Ключевые показатели':'Key performance indicators','Операционная аналитика':'Operational analytics','Маркетплейсы':'Marketplaces','Рекомендации AI Director':'AI Director recommendations','Общий статус':'Overall status','Всего заказов':'Total orders','Доступный остаток':'Available stock','Всего рисков':'Total risks','Доставка вовремя':'On-time delivery','Структура заказов':'Order breakdown','Складские запасы':'Warehouse inventory','Доступно':'Available','В резерве':'Reserved','Высокий приоритет':'High priority','Средний приоритет':'Medium priority','Низкий приоритет':'Low priority',
    'EXECUTIVE OVERVIEW':'EXECUTIVE OVERVIEW','Добро пожаловать в AI Logistics Director':'Welcome to AI Logistics Director','Единый центр контроля логистики Ozon и Wildberries. Мониторинг, аналитика и рекомендации на основе доступных данных.':'A unified logistics control center for Ozon and Wildberries. Monitoring, analytics, and recommendations based on available data.','Текущая операционная картина':'Current operational overview','API подключён':'API connected','активных':'active','высокого приоритета':'high priority','просроченных заказов':'overdue orders','Заказы и складские запасы':'Orders and inventory','Распределение по статусам':'Breakdown by status','Доступный остаток и резерв':'Available and reserved stock','Всего физически:':'Total physical stock:','Сравнение операционных показателей':'Operational performance comparison','Операции маркетплейса':'Marketplace operations','Активные':'Active','Просроченные':'Overdue','Вовремя доставлено':'Delivered on time','Требуют пополнения':'Need replenishment','Приоритетные действия на основе анализа данных':'Priority actions based on data analysis','рекомендаций':'recommendations','Новых рекомендаций нет':'No new recommendations','AI Director не обнаружил действий, требующих внимания':'AI Director found no actions requiring attention','Рекомендуемое действие:':'Suggested action:','Требуется подтверждение человека':'Human approval required','Решение: одобрено':'Decision: approved','Решение: отклонено':'Decision: rejected','Комментарий руководителя:':'Manager comment:','Комментарий руководителя (необязательно)':'Manager comment (optional)','Укажите причину или дополнительные пояснения...':'Add a reason or further details...','Сохранение...':'Saving...','Одобрить':'Approve','Отклонить':'Reject','EXECUTIVE SUMMARY':'EXECUTIVE SUMMARY','Не удалось получить данные':'Unable to retrieve data','Проверь, что backend запущен и доступен по адресу':'Make sure the backend is running and available at','Повторить':'Retry','Загружаем данные логистической системы...':'Loading logistics data...','Подключаемся к AI Logistics Director API':'Connecting to the AI Logistics Director API','AI decision mode':'AI decision mode','Раздел будет подключён':'This section will be available soon','Последнее обновление:':'Last updated:','Ожидание данных':'Waiting for data',
  },
  ar: {
    'Обзор':'نظرة عامة','AI Assistant':'المساعد الذكي','Заказы':'الطلبات','Запасы':'المخزون','Склады':'المستودعات','Прогноз спроса':'توقعات الطلب','Пополнение':'إعادة التوريد','Доставка и SLA':'التوصيل واتفاقية مستوى الخدمة','Управление рисками':'إدارة المخاطر',
    'Панель управления':'لوحة التحكم','Обновить':'تحديث','Язык интерфейса':'لغة الواجهة','Система работает нормально':'النظام يعمل بشكل طبيعي','Требуется внимание':'يتطلب الانتباه','Критическое состояние':'حالة حرجة',
    'Ключевые показатели':'مؤشرات الأداء الرئيسية','Операционная аналитика':'التحليلات التشغيلية','Маркетплейсы':'الأسواق الإلكترونية','Рекомендации AI Director':'توصيات مدير الذكاء الاصطناعي','Общий статус':'الحالة العامة','Всего заказов':'إجمالي الطلبات','Доступный остаток':'المخزون المتاح','Всего рисков':'إجمالي المخاطر','Доставка вовремя':'التسليم في الموعد','Структура заказов':'توزيع الطلبات','Складские запасы':'مخزون المستودعات','Доступно':'متاح','В резерве':'محجوز','Высокий приоритет':'أولوية عالية','Средний приоритет':'أولوية متوسطة','Низкий приоритет':'أولوية منخفضة',
    'EXECUTIVE OVERVIEW':'نظرة تنفيذية عامة','Добро пожаловать в AI Logistics Director':'مرحباً بك في مدير الخدمات اللوجستية الذكي','Единый центр контроля логистики Ozon и Wildberries. Мониторинг, аналитика и рекомендации на основе доступных данных.':'مركز موحد لمراقبة الخدمات اللوجستية في Ozon وWildberries. مراقبة وتحليلات وتوصيات بناءً على البيانات المتاحة.','Текущая операционная картина':'الوضع التشغيلي الحالي','API подключён':'واجهة API متصلة','активных':'نشطة','высокого приоритета':'ذات أولوية عالية','просроченных заказов':'طلبات متأخرة','Заказы и складские запасы':'الطلبات ومخزون المستودعات','Распределение по статусам':'التوزيع حسب الحالة','Доступный остаток и резерв':'المخزون المتاح والمحجوز','Всего физически:':'إجمالي المخزون الفعلي:','Сравнение операционных показателей':'مقارنة مؤشرات الأداء التشغيلي','Операции маркетплейса':'عمليات السوق الإلكتروني','Активные':'نشطة','Просроченные':'متأخرة','Вовремя доставлено':'تم التسليم في الموعد','Требуют пополнения':'تحتاج إلى إعادة التوريد','Приоритетные действия на основе анализа данных':'الإجراءات ذات الأولوية بناءً على تحليل البيانات','рекомендаций':'توصيات','Новых рекомендаций нет':'لا توجد توصيات جديدة','AI Director не обнаружил действий, требующих внимания':'لم يحدد مدير الذكاء الاصطناعي إجراءات تتطلب الانتباه','Рекомендуемое действие:':'الإجراء المقترح:','Требуется подтверждение человека':'مطلوب اعتماد بشري','Решение: одобрено':'القرار: تمت الموافقة','Решение: отклонено':'القرار: مرفوض','Комментарий руководителя:':'تعليق المدير:','Комментарий руководителя (необязательно)':'تعليق المدير (اختياري)','Укажите причину или дополнительные пояснения...':'أدخل السبب أو أي تفاصيل إضافية...','Сохранение...':'جارٍ الحفظ...','Одобрить':'موافقة','Отклонить':'رفض','EXECUTIVE SUMMARY':'الملخص التنفيذي','Не удалось получить данные':'تعذر جلب البيانات','Проверь, что backend запущен и доступен по адресу':'تأكد من تشغيل الخادم الخلفي وإمكانية الوصول إليه على','Повторить':'إعادة المحاولة','Загружаем данные логистической системы...':'جارٍ تحميل بيانات النظام اللوجستي...','Подключаемся к AI Logistics Director API':'جارٍ الاتصال بواجهة مدير الخدمات اللوجستية الذكي','AI decision mode':'وضع قرارات الذكاء الاصطناعي','Раздел будет подключён':'سيتم إتاحة هذا القسم قريباً','Последнее обновление:':'آخر تحديث:','Ожидание данных':'في انتظار البيانات',
  },
}
function translate(text: string, language: Language): string {
  return translations[language][text] ?? text
}

const navigation = [
  { label: 'Обзор', icon: LayoutDashboard },
  { label: 'AI Assistant', icon: BrainCircuit },
  { label: 'Заказы', icon: ShoppingCart },
  { label: 'Запасы', icon: Boxes },
  { label: 'Склады', icon: Warehouse },
  { label: 'Прогноз спроса', icon: Activity },
  { label: 'Пополнение', icon: Package },
  { label: 'Доставка и SLA', icon: Truck },
  { label: 'Управление рисками', icon: AlertTriangle },
]

function formatNumber(value?: number) {
  return new Intl.NumberFormat('ru-RU').format(value ?? 0)
}

function formatPercent(value?: number) {
  return `${(value ?? 0).toFixed(1)}%`
}

function formatDecisionDate(value: string, language: Language) {
  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return value
  }

  return date.toLocaleString(language === 'ru' ? 'ru-RU' : language === 'ar' ? 'ar' : 'en-GB')
}

function getStatusLabel(status: Overview['overall_status'], language: Language) {
  const label = status === 'HEALTHY'
    ? 'Система работает нормально'
    : status === 'WARNING'
      ? 'Требуется внимание'
      : 'Критическое состояние'
  return translate(label, language)
}

function getPriorityClass(priority: string) {
  const normalized = priority.toUpperCase()
  if (normalized === 'HIGH') return 'priority-high'
  if (normalized === 'MEDIUM') return 'priority-medium'
  return 'priority-low'
}


function App() {
  const [overview, setOverview] = useState<Overview | null>(null)
  const [activePage, setActivePage] = useState('Обзор')
  const [language, setLanguage] = useState<Language>(() => {
    const saved = localStorage.getItem('ai-logistics-language')
    return saved === 'en' || saved === 'ar' || saved === 'ru' ? saved : 'en'
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [lastUpdated, setLastUpdated] = useState('')
  const [decisions, setDecisions] = useState<Record<string, DirectorDecision>>({})
  const [decisionComments, setDecisionComments] = useState<Record<string, string>>({})
  const [decisionLoadingId, setDecisionLoadingId] = useState<string | null>(null)
  const [decisionError, setDecisionError] = useState('')

  const loadOverview = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await fetch('/api/v1/ai-director/overview')

      if (!response.ok) {
        throw new Error(`Ошибка API: HTTP ${response.status}`)
      }

      const data: Overview = await response.json()
      setOverview(data)
      setLastUpdated(new Date().toLocaleTimeString('ru-RU'))
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Не удалось загрузить данные AI Logistics Director',
      )
    } finally {
      setLoading(false)
    }
  }, [])

  const loadDecisions = useCallback(async () => {
  try {
    const response = await fetch('/api/v1/ai-director/decisions')

    if (!response.ok) {
      throw new Error(`Не удалось загрузить решения: HTTP ${response.status}`)
    }

    const data: DirectorDecisionList = await response.json()

    const decisionsMap: Record<string, DirectorDecision> = {}

    data.decisions.forEach((decision) => {
      decisionsMap[decision.recommendation_id] = decision
    })

    setDecisions(decisionsMap)
    setDecisionError('')
  } catch (err) {
    setDecisionError(
      err instanceof Error ? err.message : 'Ошибка загрузки решений',
    )
  }
}, [])

const handleDecision = async (
  recommendationId: string,
  action: 'approve' | 'reject',
) => {
  setDecisionLoadingId(recommendationId)
  setDecisionError('')

  try {
    const comment = decisionComments[recommendationId]?.trim() || null

    const response = await fetch(
      `/api/v1/ai-director/decisions/${encodeURIComponent(recommendationId)}/${action}`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ comment }),
      },
    )

    if (!response.ok) {
      const errorData = await response.json().catch(() => null)

      throw new Error(
        errorData?.detail || `Ошибка сохранения решения: HTTP ${response.status}`,
      )
    }

    const savedDecision: DirectorDecision = await response.json()

    setDecisions((previous) => ({
      ...previous,
      [recommendationId]: savedDecision,
    }))

    setDecisionComments((previous) => ({
      ...previous,
      [recommendationId]: '',
    }))
  } catch (err) {
    setDecisionError(
      err instanceof Error ? err.message : 'Не удалось сохранить решение',
    )
  } finally {
    setDecisionLoadingId(null)
  }
}

  useEffect(() => {
    localStorage.setItem('ai-logistics-language', language)
  }, [language])

  useEffect(() => {
  void loadOverview()
  void loadDecisions()
}, [loadOverview, loadDecisions])

  const metrics = overview?.metrics

  const orderChartData = overview
    ? [
        { name: translate('Активные', language), value: metrics?.active_orders ?? 0 },
        { name: language === 'ru' ? 'Доставлены' : language === 'en' ? 'Delivered' : 'تم التسليم', value: metrics?.delivered_orders ?? 0 },
        { name: language === 'ru' ? 'Отменены' : language === 'en' ? 'Cancelled' : 'ملغاة', value: metrics?.cancelled_orders ?? 0 },
      ]
    : []

  const stockChartData = overview
    ? [
        { name: translate('Доступно', language), value: metrics?.available_stock ?? 0 },
        { name: language === 'ru' ? 'Резерв' : language === 'en' ? 'Reserved' : 'محجوز', value: metrics?.reserved_stock ?? 0 },
      ]
    : []

  const chartColors = ['#7665d8', '#32b99a', '#f0a34a']

  return (
    <div
      className={`app-shell ${language === 'ar' ? 'app-rtl' : ''}`}
      dir={language === 'ar' ? 'rtl' : 'ltr'}
    >
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={25} />
          </div>
          <div>
            <div className="brand-name">LOGISTICS AI</div>
            <div className="brand-subtitle">Intelligent Director</div>
          </div>
        </div>

        <div className="sidebar-label">{language === 'ru' ? 'РАБОЧАЯ ОБЛАСТЬ' : language === 'ar' ? 'مساحة العمل' : 'WORKSPACE'}</div>
        <div className="language-picker" style={{ margin: '16px 18px', display: 'grid', gap: '7px' }}>
          <label htmlFor="language-select" style={{ fontSize: '11px', opacity: 0.7 }}>
            {translate('Язык интерфейса', language)}
          </label>
          <select
            id="language-select"
            value={language}
            onChange={(event) => setLanguage(event.target.value as Language)}
            style={{
              width: '100%',
              padding: '9px 10px',
              borderRadius: '9px',
              border: '1px solid var(--border, #e5e1f2)',
              background: 'var(--surface, #fff)',
              color: 'inherit',
            }}
          >
            <option value="ru">🇷🇺 Русский</option>
            <option value="en">🇬🇧 English</option>
            <option value="ar">🇸🇦 العربية</option>
          </select>
        </div>

       
 <nav className="navigation">
  {navigation.map((item) => {
    const Icon = item.icon
    const isAvailable = [
  'Обзор',
  'AI Assistant',
  'Заказы',
  'Запасы',
  'Склады',
  'Прогноз спроса',
  'Пополнение',
  'Доставка и SLA',
  'Управление рисками',
].includes(item.label)
    const isActive = activePage === item.label

    return (
      <button
        type="button"
        className={`nav-item ${isActive ? 'active' : ''}`}
        key={item.label}
        title={
          isAvailable
            ? item.label
            : 'Раздел будет подключён'
        }
        disabled={!isAvailable}
        onClick={() => {
          if (isAvailable) {
            setActivePage(item.label)
          }
        }}
      >
        <Icon size={19} />
        <span>{translate(item.label, language)}</span>
        {isActive && <span className="active-dot" />}
      </button>
    )
  })}
</nav>


        <div className="sidebar-bottom">
          <div className="mode-card">
            <div className="mode-icon">
              <BrainCircuit size={18} />
            </div>
            <div>
              <strong>{translate('AI decision mode', language)}</strong>
              <span>{overview?.decision_mode ?? (language === 'ru' ? 'С участием человека' : language === 'ar' ? 'بمشاركة بشرية' : 'Human approval')}</span>
            </div>
          </div>
          <div className="sidebar-footer">AI Logistics Director · v1.0</div>
        </div>
      </aside>

      <style>{`
          .app-rtl .sidebar { right: 0; left: auto; }
          .app-rtl .main-content { margin-left: 0;}
          .app-rtl .nav-item, .app-rtl .sidebar-label, .app-rtl .mode-card { direction: rtl; text-align: right; }
          .app-rtl .page-footer, .app-rtl .page-footer-heading, .app-rtl .page-footer-actions { direction: rtl; }
          .page-footer-heading { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; margin-bottom: 10px; }
          .page-footer-actions { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
        `}</style>
        <main className="main-content">
       

        {error && (
          <div className="error-banner">
            <AlertTriangle size={20} />
            <div>
              <strong>{translate('Не удалось получить данные', language)}</strong>
              <p>{error}</p>
              <span>
                Проверь, что backend запущен и доступен по адресу
                http://127.0.0.1:8000
              </span>
            </div>
            <button onClick={() => void loadOverview()}>{translate('Повторить', language)}</button>
          </div>
        )}

        {loading && !overview && (
          <div className="loading-panel">
            <RefreshCw size={25} className="spinning" />
             <strong>{translate('Загружаем данные логистической системы...', language)}</strong>         
     <span>{translate('Подключаемся к AI Logistics Director API', language)}</span>
          </div>
        )}

        {activePage === 'Обзор' && overview && metrics && (
          <>
            <section className="welcome-row">
              <div>
                <div className="eyebrow">{translate('EXECUTIVE OVERVIEW', language)}</div>
                <h2>{translate('Добро пожаловать в AI Logistics Director', language)}</h2>
                <p>{translate('Единый центр контроля логистики Ozon и Wildberries. Мониторинг, аналитика и рекомендации на основе доступных данных.', language)}</p>
              </div>

              <div className={`system-status status-${overview.overall_status.toLowerCase()}`}>
                <div className="status-icon">
                  {overview.overall_status === 'HEALTHY' ? (
                    <CheckCircle2 size={23} />
                  ) : (
                    <AlertTriangle size={23} />
                  )}
                </div>
                <div>
                  <span>{translate('Общий статус', language)}</span>
                  <strong>{getStatusLabel(overview.overall_status, language)}</strong>
                </div>
              </div>
            </section>

            <section className="section-heading">
              <div>
                <h3>{translate('Ключевые показатели', language)}</h3>
                <p>{translate('Текущая операционная картина', language)}</p>
              </div>
              <span className="live-label">
                <span className="indicator-dot" />
                {translate('API connected', language)}
              </span>
            </section>

            <section className="kpi-grid">
              <KpiCard
                title={translate('Всего заказов', language)}
                value={formatNumber(metrics.total_orders)}
                subtitle={`${formatNumber(metrics.active_orders)} ${translate('активных', language)}`}
                icon={<ShoppingCart size={20} />}
                color="purple"
              />
              <KpiCard
                title={translate('Доступный остаток', language)}
                value={formatNumber(metrics.available_stock)}
                subtitle={`${formatNumber(metrics.total_inventory_products)} SKU`}
                icon={<Boxes size={20} />}
                color="blue"
              />
              <KpiCard
                title={translate('Всего рисков', language)}
                value={formatNumber(metrics.total_risks)}
                subtitle={`${formatNumber(metrics.high_risks)} ${translate('высокого приоритета', language)}`}
                icon={<AlertTriangle size={20} />}
                color="orange"
              />
              <KpiCard
                title={translate('Доставка вовремя', language)}
                value={formatPercent(metrics.on_time_delivery_rate)}
                subtitle={`${formatNumber(metrics.overdue_orders)} ${translate('просроченных заказов', language)}`}
                icon={<Truck size={20} />}
                color="green"
              />
            </section>

            <section className="section-heading">
              <div>
                <h3>{translate('Операционная аналитика', language)}</h3>
                <p>{translate('Заказы и складские запасы', language)}</p>
              </div>
            </section>

            <section className="charts-grid">
              <div className="dashboard-card chart-card">
                <div className="card-heading">
                  <div>
                    <h3>{translate('Структура заказов', language)}</h3>
                    <p>{translate('Распределение по статусам', language)}</p>
                  </div>
                  <div className="card-icon purple-icon">
                    <ShoppingCart size={19} />
                  </div>
                </div>

                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={orderChartData} barSize={42}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="name" tickLine={false} axisLine={false} />
                      <YAxis allowDecimals={false} tickLine={false} axisLine={false} />
                      <Tooltip />
                      <Bar dataKey="value" radius={[7, 7, 0, 0]}>
                        {orderChartData.map((entry, index) => (
                          <Cell
                            key={entry.name}
                            fill={chartColors[index % chartColors.length]}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="dashboard-card chart-card">
                <div className="card-heading">
                  <div>
                    <h3>{translate('Складские запасы', language)}</h3>
                    <p>{translate('Доступный остаток и резерв', language)}</p>
                  </div>
                  <div className="card-icon blue-icon">
                    <Warehouse size={19} />
                  </div>
                </div>

                <div className="stock-chart-layout">
                  <div className="stock-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={stockChartData}
                          dataKey="value"
                          nameKey="name"
                          innerRadius={58}
                          outerRadius={83}
                          paddingAngle={4}
                        >
                          <Cell fill="#7665d8" />
                          <Cell fill="#b9b0ed" />
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="stock-legend">
                    <div>
                      <span className="legend-dot available-dot" />
                      <span>{translate('Доступно', language)}</span>
                      <strong>{formatNumber(metrics.available_stock)}</strong>
                    </div>
                    <div>
                      <span className="legend-dot reserved-dot" />
                      <span>{translate('В резерве', language)}</span>
                      <strong>{formatNumber(metrics.reserved_stock)}</strong>
                    </div>
                    <div className="stock-total">{translate('Всего физически:', language)} {formatNumber(metrics.physical_stock)}</div>
                  </div>
                </div>
              </div>
            </section>

            <section className="section-heading">
              <div>
                <h3>{translate('Маркетплейсы', language)}</h3>
                <p>{translate('Сравнение операционных показателей', language)}</p>
              </div>
            </section>

            <section className="marketplace-grid">
              {overview.marketplaces.map((marketplace) => {
                const isOzon = marketplace.marketplace.toUpperCase() === 'OZON'

                return (
                  <div className="dashboard-card marketplace-card" key={marketplace.marketplace}>
                    <div className="marketplace-heading">
                      <div className={`marketplace-logo ${isOzon ? 'ozon-logo' : 'wb-logo'}`}>
                        {isOzon ? 'O' : 'WB'}
                      </div>
                      <div>
                        <h3>{marketplace.marketplace}</h3>
                        <span>{translate('Операции маркетплейса', language)}</span>
                      </div>
                      <ChevronRight size={19} />
                    </div>

                    <div className="marketplace-stats">
                      <div>
                        <span>{translate('Заказы', language)}</span>
                        <strong>{formatNumber(marketplace.total_orders)}</strong>
                      </div>
                      <div>
                        <span>{translate('Активные', language)}</span>
                        <strong>{formatNumber(marketplace.active_orders)}</strong>
                      </div>
                      <div>
                        <span>{translate('Доступный остаток', language)}</span>
                        <strong>{formatNumber(marketplace.available_stock)}</strong>
                      </div>
                      <div>
                        <span>{translate('Просроченные', language)}</span>
                        <strong>{formatNumber(marketplace.overdue_orders)}</strong>
                      </div>
                      <div>
                        <span>{translate('Вовремя доставлено', language)}</span>
                        <strong>{formatPercent(marketplace.on_time_delivery_rate)}</strong>
                      </div>
                      <div>
                        <span>{translate('Требуют пополнения', language)}</span>
                        <strong>{formatNumber(marketplace.products_to_replenish)}</strong>
                      </div>
                    </div>
                  </div>
                )
              })}
            </section>

            <section className="section-heading">
              <div>
                <h3>{translate('Рекомендации AI Director', language)}</h3>
                <p>{translate('Приоритетные действия на основе анализа данных', language)}</p>
              </div>
              <span className="recommendation-count">
                {formatNumber(overview.total_recommendations)} {translate('рекомендаций', language)}
              </span>
            </section>

            <section className="recommendation-summary">
              <div className="recommendation-stat high-stat">
                <span>{translate('Высокий приоритет', language)}</span>
                <strong>{formatNumber(overview.high_priority_recommendations)}</strong>
              </div>
              <div className="recommendation-stat medium-stat">
                <span>{translate('Средний приоритет', language)}</span>
                <strong>{formatNumber(overview.medium_priority_recommendations)}</strong>
              </div>
              <div className="recommendation-stat low-stat">
                <span>{translate('Низкий приоритет', language)}</span>
                <strong>{formatNumber(overview.low_priority_recommendations)}</strong>
              </div>
            </section>


            {decisionError && (
  <div className="decision-error">
    <AlertTriangle size={16} />
    <span>{decisionError}</span>
  </div>
)}
            <section className="recommendations-list">
              {overview.recommendations.length === 0 ? (
                <div className="dashboard-card empty-state">
                  <CheckCircle2 size={25} />
                  <strong>{translate('Новых рекомендаций нет', language)}</strong>
                  <span>{translate('AI Director не обнаружил действий, требующих внимания', language)}</span>
                </div>
              ) : (
                overview.recommendations.map((recommendation) => {
                const decision = decisions[recommendation.recommendation_id]

                    return (
                  <div className="dashboard-card recommendation-card" key={recommendation.recommendation_id}>
                    <div className="recommendation-main">
                      <div className={`recommendation-icon ${getPriorityClass(recommendation.priority)}`}>
                        <AlertTriangle size={19} />
                      </div>
                      <div className="recommendation-content">
                        <div className="recommendation-meta">
                          <span className={`priority-badge ${getPriorityClass(recommendation.priority)}`}>
                            {recommendation.priority}
                          </span>
                          <span>{recommendation.category}</span>
                          {recommendation.marketplace && (
                            <span>{recommendation.marketplace}</span>
                          )}
                        </div>
                        <h4>{recommendation.title}</h4>
                        <p>{recommendation.description}</p>
                        <div className="suggested-action">
                          <strong>{translate('Рекомендуемое действие:', language)}</strong> {recommendation.suggested_action}
                        </div>
                       {recommendation.requires_approval && (
  <>
    <div className="approval-note">
      <Clock3 size={14} />
      {translate('Требуется подтверждение человека', language)}
    </div>

    {decision ? (
      <div className={`decision-status ${decision.action.toLowerCase()}`}>
        <div className="decision-status-heading">
          <strong>
            {decision.action === 'APPROVED'
              ? translate('Решение: одобрено', language)
              : translate('Решение: отклонено', language)}
          </strong>
          <span>{formatDecisionDate(decision.decided_at, language)}</span>
        </div>

        {decision.comment && (
          <p>{translate('Комментарий руководителя:', language)} {decision.comment}</p>
        )}
      </div>
    ) : (
      <div className="decision-panel">
        <label htmlFor={`decision-comment-${recommendation.recommendation_id}`}>
          {translate('Комментарий руководителя (необязательно)', language)}
        </label>

        <textarea
          id={`decision-comment-${recommendation.recommendation_id}`}
          value={decisionComments[recommendation.recommendation_id] ?? ''}
          onChange={(event) =>
            setDecisionComments((previous) => ({
              ...previous,
              [recommendation.recommendation_id]: event.target.value,
            }))
          }
          placeholder={translate('Укажите причину или дополнительные пояснения...', language)}
          rows={2}
          disabled={decisionLoadingId !== null}
        />

        <div className="decision-actions">
          <button
            type="button"
            className="decision-button decision-approve"
            disabled={decisionLoadingId !== null}
            onClick={() =>
              void handleDecision(recommendation.recommendation_id, 'approve')
            }
          >
            {decisionLoadingId === recommendation.recommendation_id
              ? translate('Сохранение...', language)
              : translate('Одобрить', language)}
          </button>

          <button
            type="button"
            className="decision-button decision-reject"
            disabled={decisionLoadingId !== null}
            onClick={() =>
              void handleDecision(recommendation.recommendation_id, 'reject')
            }
          >
            {decisionLoadingId === recommendation.recommendation_id
              ? translate('Сохранение...', language)
              : translate('Отклонить', language)}
          </button>
        </div>
      </div>
    )}
  </>
)}
                      </div>
                    </div>
                   </div>
                )
              })
              )}
            </section>

            <section className="executive-summary">
              <div className="summary-icon">
                <BrainCircuit size={22} />
              </div>
              <div>
                <span>{translate('EXECUTIVE SUMMARY', language)}</span>
                <p>{overview.executive_summary}</p>
              </div>
            </section>
          </>
        )}
        {activePage === 'AI Assistant' && <Assistant language={language} />}

        {activePage === 'Заказы' && <Orders language={language} />}

        {activePage === 'Склады' && <Warehouses language={language} />}
        {activePage === 'Пополнение' && <Replenishment language={language} />}
        {activePage === 'Прогноз спроса' && <Forecast language={language} />}
        {activePage === 'Запасы' && <Inventory language={language} />}
        {activePage === 'Доставка и SLA' && <Delivery language={language} />}
        {activePage === 'Управление рисками' && <Risks language={language} />}

        <footer className="page-footer">
          <div className="page-footer-heading">
            <strong>{translate('Панель управления', language)}</strong>
            <span>
              {lastUpdated
                ? `${translate('Последнее обновление:', language)} ${lastUpdated}`
                : translate('Ожидание данных', language)}
            </span>
          </div>
          <div className="page-footer-actions">
            <span>AI Logistics Director · Ozon & Wildberries</span>
            {activePage === 'Обзор' && (
              <button
                type="button"
                className="refresh-button"
                onClick={() => {
                  void loadOverview()
                  void loadDecisions()
                }}
                disabled={loading}
              >
                <RefreshCw size={16} className={loading ? 'spinning' : ''} />
                {translate('Обновить', language)}
              </button>
            )}
          </div>
        </footer>
      </main>
    </div>
  )
}

type KpiCardProps = {
  title: string
  value: string
  subtitle: string
  icon: React.ReactNode
  color: string
}

function KpiCard({ title, value, subtitle, icon, color }: KpiCardProps) {
  return (
    <div className="dashboard-card kpi-card">
      <div className="kpi-top">
        <span>{title}</span>
        <div className={`kpi-icon ${color}`}>{icon}</div>
      </div>
      <strong className="kpi-value">{value}</strong>
      <div className="kpi-subtitle">{subtitle}</div>
    </div>
  )
}
export default App