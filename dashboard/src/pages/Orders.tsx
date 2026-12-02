
import { Fragment, useEffect, useMemo, useState } from 'react'
import {
  Truck,
  CheckCircle2,
  XCircle,
  Clock,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import type { Language } from '../types'
import './OperationalPages.css'

type OrderItem = {
  sku: string
  quantity: number
  unit_price: string
}

type Order = {
  order_id: string
  marketplace: 'OZON' | 'WB'
  fulfillment_type: 'FBS' | 'FBO'
  status: string
  created_at: string
  updated_at: string
  delivery_deadline: string | null
  warehouse: string
  tracking_number: string | null
  incident: string | null
  items: OrderItem[]
}

type OrdersResponse = {
  success: boolean
  total: number
  orders: Order[]
}

type Props = {
  language: Language
}

const translations = {
  ru: {
    title: 'Заказы',
    subtitle: 'Управление заказами OZON и Wildberries',
    refresh: 'Обновить',
    retry: 'Повторить',
    total: 'Всего заказов',
    active: 'Активные',
    delivered: 'Доставленные',
    cancelled: 'Отменённые',
    search: 'Поиск по заказу, SKU или складу...',
    allMarketplaces: 'Все маркетплейсы',
    allStatuses: 'Все статусы',
    marketplace: 'Маркетплейс',
    type: 'Тип',
    status: 'Статус',
    warehouse: 'Склад',
    deadline: 'Дедлайн доставки',
    contents: 'Состав',
    details: 'Детали',
    loading: 'Загружаем заказы...',
    loadError: 'Не удалось загрузить заказы',
    empty: 'Заказы по выбранным фильтрам не найдены',
    notSpecified: 'Не указан',
    awaitingPackaging: 'Ожидает упаковки',
    awaitingDelivery: 'Ожидает передачи',
    inDelivery: 'В доставке',
    deliveredStatus: 'Доставлен',
    cancelledStatus: 'Отменён',
    positions: 'поз.',
    orderContents: 'Состав заказа',
    pieces: 'шт.',
    logistics: 'Логистика',
    tracking: 'Трек-номер:',
    notAssigned: 'Не назначен',
    updated: 'Обновлён:',
    incident: 'Инцидент',
    shown: 'Показано',
    of: 'из',
    orders: 'заказов.',
    detailsHint: 'Нажмите кнопку в столбце «Детали», чтобы раскрыть информацию о заказе.',
    serverError: 'Ошибка сервера',
    invalidResponse: 'Некорректный формат ответа API',
    loadFailed: 'Не удалось загрузить заказы',
    showDetails: 'Показать детали заказа',
  },
  en: {
    title: 'Orders',
    subtitle: 'OZON and Wildberries order management',
    refresh: 'Refresh',
    retry: 'Retry',
    total: 'Total orders',
    active: 'Active',
    delivered: 'Delivered',
    cancelled: 'Cancelled',
    search: 'Search by order, SKU or warehouse...',
    allMarketplaces: 'All marketplaces',
    allStatuses: 'All statuses',
    marketplace: 'Marketplace',
    type: 'Type',
    status: 'Status',
    warehouse: 'Warehouse',
    deadline: 'Delivery deadline',
    contents: 'Items',
    details: 'Details',
    loading: 'Loading orders...',
    loadError: 'Could not load orders',
    empty: 'No orders found for the selected filters',
    notSpecified: 'Not specified',
    awaitingPackaging: 'Awaiting packaging',
    awaitingDelivery: 'Awaiting handover',
    inDelivery: 'In delivery',
    deliveredStatus: 'Delivered',
    cancelledStatus: 'Cancelled',
    positions: 'items',
    orderContents: 'Order contents',
    pieces: 'pcs.',
    logistics: 'Logistics',
    tracking: 'Tracking number:',
    notAssigned: 'Not assigned',
    updated: 'Updated:',
    incident: 'Incident',
    shown: 'Showing',
    of: 'of',
    orders: 'orders.',
    detailsHint: 'Click the button in the Details column to expand order information.',
    serverError: 'Server error',
    invalidResponse: 'Invalid API response format',
    loadFailed: 'Could not load orders',
    showDetails: 'Show order details',
  },
  ar: {
    title: 'الطلبات',
    subtitle: 'إدارة طلبات OZON وWildberries',
    refresh: 'تحديث',
    retry: 'إعادة المحاولة',
    total: 'إجمالي الطلبات',
    active: 'النشطة',
    delivered: 'تم تسليمها',
    cancelled: 'الملغاة',
    search: 'البحث حسب الطلب أو SKU أو المستودع...',
    allMarketplaces: 'جميع الأسواق',
    allStatuses: 'جميع الحالات',
    marketplace: 'السوق',
    type: 'النوع',
    status: 'الحالة',
    warehouse: 'المستودع',
    deadline: 'موعد التسليم النهائي',
    contents: 'المحتويات',
    details: 'التفاصيل',
    loading: 'جارٍ تحميل الطلبات...',
    loadError: 'تعذر تحميل الطلبات',
    empty: 'لم يتم العثور على طلبات تطابق عوامل التصفية',
    notSpecified: 'غير محدد',
    awaitingPackaging: 'بانتظار التغليف',
    awaitingDelivery: 'بانتظار التسليم',
    inDelivery: 'قيد التوصيل',
    deliveredStatus: 'تم التسليم',
    cancelledStatus: 'ملغى',
    positions: 'عناصر',
    orderContents: 'محتويات الطلب',
    pieces: 'قطع',
    logistics: 'الخدمات اللوجستية',
    tracking: 'رقم التتبع:',
    notAssigned: 'غير مخصص',
    updated: 'تم التحديث:',
    incident: 'حادث',
    shown: 'عرض',
    of: 'من',
    orders: 'طلبات.',
    detailsHint: 'اضغط على الزر في عمود التفاصيل لعرض معلومات الطلب.',
    serverError: 'خطأ في الخادم',
    invalidResponse: 'تنسيق استجابة API غير صالح',
    loadFailed: 'تعذر تحميل الطلبات',
    showDetails: 'عرض تفاصيل الطلب',
  },
}

const statusKeys: Record<string, keyof typeof translations.ru> = {
  AWAITING_PACKAGING: 'awaitingPackaging',
  AWAITING_DELIVER: 'awaitingDelivery',
  IN_DELIVERY: 'inDelivery',
  DELIVERED: 'deliveredStatus',
  CANCELLED: 'cancelledStatus',
}

function formatDate(value: string | null, language: Language) {
  if (!value) return translations[language].notSpecified

  const locale = language === 'ru' ? 'ru-RU' : language === 'ar' ? 'ar' : 'en-GB'

  return new Date(value).toLocaleString(locale, {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function Orders({ language }: Props) {
  const t = translations[language]

  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplace, setMarketplace] = useState('ALL')
  const [status, setStatus] = useState('ALL')
  const [expandedOrder, setExpandedOrder] = useState<string | null>(null)

  async function loadOrders() {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/orders')

      if (!response.ok) {
        throw new Error(`${t.serverError}: ${response.status}`)
      }

      const data: OrdersResponse = await response.json()

      if (!data.success || !Array.isArray(data.orders)) {
        throw new Error(t.invalidResponse)
      }

      setOrders(data.orders)
    } catch (err) {
      setError(err instanceof Error ? err.message : t.loadFailed)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadOrders()
  }, [])

  const filteredOrders = useMemo(() => {
    return orders.filter((order) => {
      const query = search.toLowerCase()

      const matchesSearch =
        order.order_id.toLowerCase().includes(query) ||
        order.warehouse.toLowerCase().includes(query) ||
        order.items.some((item) => item.sku.toLowerCase().includes(query))

      const matchesMarketplace =
        marketplace === 'ALL' || order.marketplace === marketplace

      const matchesStatus = status === 'ALL' || order.status === status

      return matchesSearch && matchesMarketplace && matchesStatus
    })
  }, [orders, search, marketplace, status])

  const delivered = orders.filter((order) => order.status === 'DELIVERED').length
  const cancelled = orders.filter((order) => order.status === 'CANCELLED').length
  const active = orders.length - delivered - cancelled

  function statusIcon(value: string) {
    if (value === 'DELIVERED') return <CheckCircle2 size={15} />
    if (value === 'CANCELLED') return <XCircle size={15} />
    if (value === 'IN_DELIVERY') return <Truck size={15} />
    return <Clock size={15} />
  }

  function getStatusClass(value: string) {
    if (value === 'CANCELLED') return 'operational-warning'
    return ''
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
          onClick={() => void loadOrders()}
          disabled={loading}
        >
          {t.refresh}
        </button>
      </div>

      {error && (
        <div className="operational-error">
          <p><AlertTriangle size={17} /> {error}</p>
          <button onClick={() => void loadOrders()}>{t.retry}</button>
        </div>
      )}

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.total}</span>
          <strong>{orders.length}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.active}</span>
          <strong>{active}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.delivered}</span>
          <strong>{delivered}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.cancelled}</span>
          <strong className={cancelled > 0 ? 'operational-warning' : ''}>
            {cancelled}
          </strong>
        </div>
      </div>

      <div className="operational-toolbar">
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder={t.search}
        />

        <select value={marketplace} onChange={(event) => setMarketplace(event.target.value)}>
          <option value="ALL">{t.allMarketplaces}</option>
          <option value="OZON">OZON</option>
          <option value="WB">Wildberries</option>
        </select>

        <select value={status} onChange={(event) => setStatus(event.target.value)}>
          <option value="ALL">{t.allStatuses}</option>
          {Object.entries(statusKeys).map(([value, key]) => (
            <option key={value} value={value}>{t[key]}</option>
          ))}
        </select>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.title}</th>
              <th>{t.marketplace}</th>
              <th>{t.type}</th>
              <th>{t.status}</th>
              <th>{t.warehouse}</th>
              <th>{t.deadline}</th>
              <th>{t.contents}</th>
              <th>{t.details}</th>
            </tr>
          </thead>

          <tbody>
            {loading ? (
              <tr><td colSpan={8} className="operational-empty">{t.loading}</td></tr>
            ) : error ? (
              <tr><td colSpan={8} className="operational-empty">{t.loadError}</td></tr>
            ) : filteredOrders.length === 0 ? (
              <tr><td colSpan={8} className="operational-empty">{t.empty}</td></tr>
            ) : (
              filteredOrders.map((order) => {
                const expanded = expandedOrder === order.order_id
                const statusKey = statusKeys[order.status]

                return (
                  <Fragment key={order.order_id}>
                    <tr>
                      <td>
                        <strong>{order.order_id}</strong>
                        <div className="operational-note">
                          {formatDate(order.created_at, language)}
                        </div>
                      </td>
                      <td>{order.marketplace === 'WB' ? 'Wildberries' : 'OZON'}</td>
                      <td>{order.fulfillment_type}</td>
                      <td>
                        <span className={getStatusClass(order.status)}>
                          {statusIcon(order.status)}{' '}
                          {statusKey ? t[statusKey] : order.status}
                        </span>
                      </td>
                      <td>{order.warehouse}</td>
                      <td>{formatDate(order.delivery_deadline, language)}</td>
                      <td>{order.items.length} {t.positions}</td>
                      <td>
                        <button
                          className="operational-refresh"
                          onClick={() => setExpandedOrder(expanded ? null : order.order_id)}
                          aria-label={t.showDetails}
                        >
                          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                        </button>
                      </td>
                    </tr>

                    {expanded && (
                      <tr>
                        <td colSpan={8}>
                          <div className="operational-note">
                            <strong>{t.orderContents}</strong>
                            {order.items.map((item, index) => (
                              <p key={`${item.sku}-${index}`}>
                                {item.sku} — {item.quantity} {t.pieces} × {item.unit_price}
                              </p>
                            ))}

                            <div>
                              <strong>{t.logistics}</strong>
                              <p>{t.tracking} {order.tracking_number ?? t.notAssigned}</p>
                              <p>{t.updated} {formatDate(order.updated_at, language)}</p>
                            </div>

                            {order.incident && (
                              <div className="operational-warning">
                                <strong>{t.incident}</strong>
                                <p>{order.incident}</p>
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    )}
                  </Fragment>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      <p className="operational-note">
        {t.shown} {filteredOrders.length} {t.of} {orders.length} {t.orders}{' '}
        {t.detailsHint}
      </p>
    </section>
  )
}

export default Orders
