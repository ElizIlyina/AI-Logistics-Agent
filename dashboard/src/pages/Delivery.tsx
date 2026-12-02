
import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle } from 'lucide-react'
import type { Language } from '../types'
import './OperationalPages.css'

interface DeliveryProps {
  language: Language
}

type DeliveryOverview = {
  total_orders: number
  delivered_orders: number
  sla_evaluated_deliveries: number
  on_time_deliveries: number
  late_deliveries: number
  on_time_rate: number
  average_delivery_time_hours: number
  overdue_orders: number
  at_risk_orders: number
  missing_deadline_orders: number
  excluded_orders: number
}

type DeliveryOrder = {
  order_id: string
  marketplace: 'OZON' | 'WB'
  fulfillment_type: string
  order_status: string
  sla_status: string
  delivery_deadline: string | null
  delivered_at: string | null
  delivery_time_hours: number | null
  delay_hours: number | null
  hours_until_deadline: number | null
}

type MarketplaceDelivery = {
  marketplace: 'OZON' | 'WB'
  total_orders: number
  delivered_orders: number
  on_time_deliveries: number
  late_deliveries: number
  on_time_rate: number
  overdue_orders: number
  at_risk_orders: number
}

type OverviewResponse = {
  success: boolean
  overview: DeliveryOverview
}

type OrdersResponse = {
  success: boolean
  total: number
  orders: DeliveryOrder[]
}

type MarketplacesResponse = {
  success: boolean
  marketplaces: MarketplaceDelivery[]
}

const translations = {
  ru: {
    title: 'Доставка и SLA',
    subtitle: 'Контроль сроков доставки и выполнения SLA по OZON и Wildberries',
    refresh: 'Обновить',
    retry: 'Повторить',
    totalOrders: 'Всего заказов',
    delivered: 'Доставлено',
    onTime: 'Доставлено в срок',
    overdue: 'Просроченные заказы',
    averageTime: 'Среднее время доставки',
    noDeadline: 'Без дедлайна',
    marketplace: 'Маркетплейс',
    total: 'Всего заказов',
    late: 'С опозданием',
    onTimeRate: 'Процент в срок',
    atRisk: 'Под риском',
    loadingComparison: 'Загружаем сравнение маркетплейсов...',
    noComparison: 'Нет данных для сравнения',
    searchPlaceholder: 'Поиск по номеру заказа или маркетплейсу...',
    allMarketplaces: 'Все маркетплейсы',
    allSla: 'Все статусы SLA',
    order: 'Заказ',
    type: 'Тип',
    orderStatus: 'Статус заказа',
    slaStatus: 'Статус SLA',
    deadline: 'Дедлайн',
    actualDelivery: 'Фактическая доставка',
    deliveryTime: 'Время доставки',
    delayHours: 'Часы просрочки',
    loadingOrders: 'Загружаем заказы...',
    loadOrdersError: 'Не удалось загрузить заказы',
    noOrders: 'Заказы по выбранным фильтрам не найдены',
    shown: 'Показано',
    of: 'из',
    orders: 'заказов.',
    note: 'Исключённые заказы и заказы без дедлайна учитываются отдельно в показателях SLA.',
    notSpecified: 'Не указан',
    hours: 'ч',
    loadError: 'Не удалось загрузить данные доставки',
    invalidResponse: 'Некорректный формат ответа API',
    fallbackError: 'Не удалось загрузить данные Delivery & SLA',
    statuses: {
      ON_TIME: 'В срок',
      LATE: 'Опоздание',
      OVERDUE: 'Просрочен',
      AT_RISK: 'Риск нарушения',
      MISSING_DEADLINE: 'Нет дедлайна',
      EXCLUDED: 'Исключён',
    },
  },
  en: {
    title: 'Delivery & SLA',
    subtitle: 'Monitor delivery deadlines and SLA performance across OZON and Wildberries',
    refresh: 'Refresh',
    retry: 'Retry',
    totalOrders: 'Total orders',
    delivered: 'Delivered',
    onTime: 'Delivered on time',
    overdue: 'Overdue orders',
    averageTime: 'Average delivery time',
    noDeadline: 'No deadline',
    marketplace: 'Marketplace',
    total: 'Total orders',
    late: 'Late deliveries',
    onTimeRate: 'On-time rate',
    atRisk: 'At risk',
    loadingComparison: 'Loading marketplace comparison...',
    noComparison: 'No comparison data available',
    searchPlaceholder: 'Search by order ID or marketplace...',
    allMarketplaces: 'All marketplaces',
    allSla: 'All SLA statuses',
    order: 'Order',
    type: 'Type',
    orderStatus: 'Order status',
    slaStatus: 'SLA status',
    deadline: 'Deadline',
    actualDelivery: 'Actual delivery',
    deliveryTime: 'Delivery time',
    delayHours: 'Delay hours',
    loadingOrders: 'Loading orders...',
    loadOrdersError: 'Could not load orders',
    noOrders: 'No orders match the selected filters',
    shown: 'Showing',
    of: 'of',
    orders: 'orders.',
    note: 'Excluded orders and orders without deadlines are tracked separately in SLA metrics.',
    notSpecified: 'Not specified',
    hours: 'h',
    loadError: 'Could not load delivery data',
    invalidResponse: 'Invalid API response format',
    fallbackError: 'Could not load Delivery & SLA data',
    statuses: {
      ON_TIME: 'On time',
      LATE: 'Late',
      OVERDUE: 'Overdue',
      AT_RISK: 'At risk',
      MISSING_DEADLINE: 'No deadline',
      EXCLUDED: 'Excluded',
    },
  },
  ar: {
    title: 'التسليم واتفاقية مستوى الخدمة',
    subtitle: 'مراقبة مواعيد التسليم وأداء مستوى الخدمة في OZON وWildberries',
    refresh: 'تحديث',
    retry: 'إعادة المحاولة',
    totalOrders: 'إجمالي الطلبات',
    delivered: 'تم التسليم',
    onTime: 'تم التسليم في الموعد',
    overdue: 'الطلبات المتأخرة',
    averageTime: 'متوسط وقت التسليم',
    noDeadline: 'بدون موعد نهائي',
    marketplace: 'السوق',
    total: 'إجمالي الطلبات',
    late: 'عمليات التسليم المتأخرة',
    onTimeRate: 'نسبة التسليم في الموعد',
    atRisk: 'معرضة للخطر',
    loadingComparison: 'جارٍ تحميل مقارنة الأسواق...',
    noComparison: 'لا توجد بيانات للمقارنة',
    searchPlaceholder: 'ابحث برقم الطلب أو السوق...',
    allMarketplaces: 'جميع الأسواق',
    allSla: 'جميع حالات مستوى الخدمة',
    order: 'الطلب',
    type: 'النوع',
    orderStatus: 'حالة الطلب',
    slaStatus: 'حالة مستوى الخدمة',
    deadline: 'الموعد النهائي',
    actualDelivery: 'التسليم الفعلي',
    deliveryTime: 'وقت التسليم',
    delayHours: 'ساعات التأخير',
    loadingOrders: 'جارٍ تحميل الطلبات...',
    loadOrdersError: 'تعذر تحميل الطلبات',
    noOrders: 'لا توجد طلبات تطابق عوامل التصفية المحددة',
    shown: 'عرض',
    of: 'من',
    orders: 'طلبات.',
    note: 'تتم متابعة الطلبات المستثناة والطلبات التي لا تحتوي على موعد نهائي بشكل منفصل ضمن مؤشرات مستوى الخدمة.',
    notSpecified: 'غير محدد',
    hours: 'س',
    loadError: 'تعذر تحميل بيانات التسليم',
    invalidResponse: 'تنسيق استجابة API غير صالح',
    fallbackError: 'تعذر تحميل بيانات التسليم واتفاقية مستوى الخدمة',
    statuses: {
      ON_TIME: 'في الموعد',
      LATE: 'متأخر',
      OVERDUE: 'تجاوز الموعد',
      AT_RISK: 'معرض لمخالفة الموعد',
      MISSING_DEADLINE: 'بدون موعد نهائي',
      EXCLUDED: 'مستثنى',
    },
  },
} satisfies Record<Language, Record<string, any>>

function Delivery({ language }: DeliveryProps) {
  const t = translations[language]
  const locale = language === 'ar' ? 'ar' : language === 'en' ? 'en' : 'ru-RU'

  const [overview, setOverview] = useState<DeliveryOverview | null>(null)
  const [orders, setOrders] = useState<DeliveryOrder[]>([])
  const [marketplaces, setMarketplaces] = useState<MarketplaceDelivery[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplaceFilter, setMarketplaceFilter] = useState('ALL')
  const [slaFilter, setSlaFilter] = useState('ALL')

  async function loadDelivery() {
    try {
      setLoading(true)
      setError('')

      const [overviewResponse, ordersResponse, marketplacesResponse] =
        await Promise.all([
          fetch('/api/v1/delivery/overview'),
          fetch('/api/v1/delivery/orders'),
          fetch('/api/v1/delivery/marketplaces'),
        ])

      if (!overviewResponse.ok || !ordersResponse.ok || !marketplacesResponse.ok) {
        throw new Error(t.loadError)
      }

      const overviewData: OverviewResponse = await overviewResponse.json()
      const ordersData: OrdersResponse = await ordersResponse.json()
      const marketplacesData: MarketplacesResponse = await marketplacesResponse.json()

      if (
        !overviewData.success ||
        !ordersData.success ||
        !marketplacesData.success ||
        !overviewData.overview ||
        !Array.isArray(ordersData.orders) ||
        !Array.isArray(marketplacesData.marketplaces)
      ) {
        throw new Error(t.invalidResponse)
      }

      setOverview(overviewData.overview)
      setOrders(ordersData.orders)
      setMarketplaces(marketplacesData.marketplaces)
    } catch (err) {
      setError(err instanceof Error ? err.message : t.fallbackError)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadDelivery()
  }, [])

  const filteredOrders = useMemo(() => {
    return orders.filter((order) => {
      const query = search.toLowerCase()

      const matchesSearch =
        order.order_id.toLowerCase().includes(query) ||
        order.marketplace.toLowerCase().includes(query)

      const matchesMarketplace =
        marketplaceFilter === 'ALL' || order.marketplace === marketplaceFilter

      const matchesSla = slaFilter === 'ALL' || order.sla_status === slaFilter

      return matchesSearch && matchesMarketplace && matchesSla
    })
  }, [orders, search, marketplaceFilter, slaFilter])

  function getSlaClass(status: string) {
    return ['OVERDUE', 'LATE', 'AT_RISK'].includes(status)
      ? 'operational-warning'
      : ''
  }

  function formatDate(value: string | null) {
    if (!value) return t.notSpecified

    return new Date(value).toLocaleString(locale, {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  function formatHours(value: number | null) {
    if (value === null) return '—'
    return `${Math.round(value)} ${t.hours}`
  }

  return (
    <section className="operational-page">
      <div className="operational-header">
        <div>
          <h1>{t.title}</h1>
          <p>{t.subtitle}</p>
        </div>
        <button
          className="operational-refresh"
          onClick={() => void loadDelivery()}
          disabled={loading}
        >
          {t.refresh}
        </button>
      </div>

      {error && (
        <div className="operational-error">
          <p><AlertTriangle size={17} /> {error}</p>
          <button onClick={() => void loadDelivery()}>{t.retry}</button>
        </div>
      )}

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.totalOrders}</span>
          <strong>{overview?.total_orders ?? '—'}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.delivered}</span>
          <strong>{overview?.delivered_orders ?? '—'}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.onTime}</span>
          <strong>{overview ? `${overview.on_time_rate}%` : '—'}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.overdue}</span>
          <strong className="operational-warning">
            {overview?.overdue_orders ?? '—'}
          </strong>
        </div>
        <div className="operational-kpi">
          <span>{t.averageTime}</span>
          <strong>
            {overview ? formatHours(overview.average_delivery_time_hours) : '—'}
          </strong>
        </div>
        <div className="operational-kpi">
          <span>{t.noDeadline}</span>
          <strong>{overview?.missing_deadline_orders ?? '—'}</strong>
        </div>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.marketplace}</th>
              <th>{t.total}</th>
              <th>{t.delivered}</th>
              <th>{t.onTime}</th>
              <th>{t.late}</th>
              <th>{t.onTimeRate}</th>
              <th>{t.overdue}</th>
              <th>{t.atRisk}</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={8} className="operational-empty">{t.loadingComparison}</td></tr>
            ) : marketplaces.length === 0 ? (
              <tr><td colSpan={8} className="operational-empty">{t.noComparison}</td></tr>
            ) : (
              marketplaces.map((item) => (
                <tr key={item.marketplace}>
                  <td><strong>{item.marketplace}</strong></td>
                  <td>{item.total_orders}</td>
                  <td>{item.delivered_orders}</td>
                  <td>{item.on_time_deliveries}</td>
                  <td>{item.late_deliveries}</td>
                  <td>{item.on_time_rate}%</td>
                  <td className={item.overdue_orders > 0 ? 'operational-warning' : ''}>
                    {item.overdue_orders}
                  </td>
                  <td>{item.at_risk_orders}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <div className="operational-toolbar">
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder={t.searchPlaceholder}
        />
        <select
          value={marketplaceFilter}
          onChange={(event) => setMarketplaceFilter(event.target.value)}
        >
          <option value="ALL">{t.allMarketplaces}</option>
          <option value="OZON">OZON</option>
          <option value="WB">Wildberries</option>
        </select>
        <select
          value={slaFilter}
          onChange={(event) => setSlaFilter(event.target.value)}
        >
          <option value="ALL">{t.allSla}</option>
          {Object.entries(t.statuses).map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.order}</th>
              <th>{t.marketplace}</th>
              <th>{t.type}</th>
              <th>{t.orderStatus}</th>
              <th>{t.slaStatus}</th>
              <th>{t.deadline}</th>
              <th>{t.actualDelivery}</th>
              <th>{t.deliveryTime}</th>
              <th>{t.delayHours}</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={9} className="operational-empty">{t.loadingOrders}</td></tr>
            ) : error ? (
              <tr><td colSpan={9} className="operational-empty">{t.loadOrdersError}</td></tr>
            ) : filteredOrders.length === 0 ? (
              <tr><td colSpan={9} className="operational-empty">{t.noOrders}</td></tr>
            ) : (
              filteredOrders.map((order) => (
                <tr key={order.order_id}>
                  <td><strong>{order.order_id}</strong></td>
                  <td>{order.marketplace}</td>
                  <td>{order.fulfillment_type}</td>
                  <td>{order.order_status}</td>
                  <td>
                    <strong className={getSlaClass(order.sla_status)}>
                      {t.statuses[order.sla_status as keyof typeof t.statuses] ?? order.sla_status}
                    </strong>
                  </td>
                  <td>{formatDate(order.delivery_deadline)}</td>
                  <td>{formatDate(order.delivered_at)}</td>
                  <td>{formatHours(order.delivery_time_hours)}</td>
                  <td className={getSlaClass(order.sla_status)}>
                    {formatHours(order.delay_hours)}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <p className="operational-note">
        {t.shown} {filteredOrders.length} {t.of} {orders.length} {t.orders}{' '}
        {t.note}
      </p>
    </section>
  )
}

export default Delivery
