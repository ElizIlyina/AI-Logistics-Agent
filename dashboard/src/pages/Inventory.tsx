
import { useEffect, useMemo, useState } from 'react'
import {
  AlertTriangle,
  Warehouse,
} from 'lucide-react'
import type { Language } from '../types'
import './OperationalPages.css'

type InventoryItem = {
  marketplace: 'OZON' | 'WB'
  sku: string
  warehouse_id: string
  quantity: number
  reserved_quantity: number
  safety_stock: number
  updated_at: string
  available_stock: number
}

type InventoryResponse = {
  success: boolean
  total: number
  inventory: InventoryItem[]
}

type Props = {
  language: Language
}

const translations = {
  ru: {
    title: 'Управление запасами',
    subtitle: 'Контроль остатков товаров OZON и Wildberries',
    refresh: 'Обновить',
    retry: 'Повторить',
    positions: 'Позиций в запасах',
    total: 'Всего единиц',
    available: 'Доступно',
    warning: 'Дефицит / на границе',
    search: 'Поиск по SKU или складу...',
    allMarketplaces: 'Все маркетплейсы',
    allLevels: 'Все уровни запасов',
    low: 'Дефицит',
    critical: 'На границе',
    normal: 'Норма',
    marketplace: 'Маркетплейс',
    sku: 'SKU',
    warehouse: 'Склад',
    quantity: 'Всего',
    reserved: 'Резерв',
    safety: 'Страховой запас',
    condition: 'Состояние',
    updated: 'Обновлено',
    loading: 'Загружаем остатки...',
    loadError: 'Не удалось загрузить данные',
    empty: 'Записи по выбранным фильтрам не найдены',
    shown: 'Показано',
    of: 'из',
    records: 'позиций.',
    explanation: 'Дефицит определяется сравнением доступного остатка со страховым запасом.',
    serverError: 'Ошибка сервера',
    invalidResponse: 'Некорректный формат ответа API',
    loadFailed: 'Не удалось загрузить остатки',
  },
  en: {
    title: 'Inventory Management',
    subtitle: 'OZON and Wildberries stock monitoring',
    refresh: 'Refresh',
    retry: 'Retry',
    positions: 'Inventory items',
    total: 'Total units',
    available: 'Available',
    warning: 'Low / critical stock',
    search: 'Search by SKU or warehouse...',
    allMarketplaces: 'All marketplaces',
    allLevels: 'All stock levels',
    low: 'Low stock',
    critical: 'Critical level',
    normal: 'Normal',
    marketplace: 'Marketplace',
    sku: 'SKU',
    warehouse: 'Warehouse',
    quantity: 'Total',
    reserved: 'Reserved',
    safety: 'Safety stock',
    condition: 'Condition',
    updated: 'Updated',
    loading: 'Loading inventory...',
    loadError: 'Could not load data',
    empty: 'No records found for the selected filters',
    shown: 'Showing',
    of: 'of',
    records: 'items.',
    explanation: 'Low stock is determined by comparing available stock with safety stock.',
    serverError: 'Server error',
    invalidResponse: 'Invalid API response format',
    loadFailed: 'Could not load inventory',
  },
  ar: {
    title: 'إدارة المخزون',
    subtitle: 'مراقبة مخزون منتجات OZON وWildberries',
    refresh: 'تحديث',
    retry: 'إعادة المحاولة',
    positions: 'عناصر المخزون',
    total: 'إجمالي الوحدات',
    available: 'المتاح',
    warning: 'مخزون منخفض أو حرج',
    search: 'البحث حسب SKU أو المستودع...',
    allMarketplaces: 'جميع الأسواق',
    allLevels: 'جميع مستويات المخزون',
    low: 'مخزون منخفض',
    critical: 'مستوى حرج',
    normal: 'طبيعي',
    marketplace: 'السوق',
    sku: 'SKU',
    warehouse: 'المستودع',
    quantity: 'الإجمالي',
    reserved: 'محجوز',
    safety: 'مخزون الأمان',
    condition: 'الحالة',
    updated: 'آخر تحديث',
    loading: 'جارٍ تحميل المخزون...',
    loadError: 'تعذر تحميل البيانات',
    empty: 'لم يتم العثور على سجلات تطابق عوامل التصفية',
    shown: 'عرض',
    of: 'من',
    records: 'عناصر.',
    explanation: 'يتم تحديد نقص المخزون بمقارنة الكمية المتاحة بمخزون الأمان.',
    serverError: 'خطأ في الخادم',
    invalidResponse: 'تنسيق استجابة API غير صالح',
    loadFailed: 'تعذر تحميل المخزون',
  },
}

function Inventory({ language }: Props) {
  const t = translations[language]

  const [items, setItems] = useState<InventoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplace, setMarketplace] = useState('ALL')
  const [stockFilter, setStockFilter] = useState('ALL')

  async function loadInventory() {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/inventory')

      if (!response.ok) {
        throw new Error(`${t.serverError}: ${response.status}`)
      }

      const data: InventoryResponse = await response.json()

      if (!data.success || !Array.isArray(data.inventory)) {
        throw new Error(t.invalidResponse)
      }

      setItems(data.inventory)
    } catch (err) {
      setError(err instanceof Error ? err.message : t.loadFailed)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadInventory()
  }, [])

  const filteredItems = useMemo(() => {
    return items.filter((item) => {
      const query = search.toLowerCase()

      const matchesSearch =
        item.sku.toLowerCase().includes(query) ||
        item.warehouse_id.toLowerCase().includes(query)

      const matchesMarketplace =
        marketplace === 'ALL' || item.marketplace === marketplace

      const isLow = item.available_stock < item.safety_stock
      const isCritical = item.available_stock === item.safety_stock

      const matchesStock =
        stockFilter === 'ALL' ||
        (stockFilter === 'LOW' && isLow) ||
        (stockFilter === 'CRITICAL' && isCritical) ||
        (stockFilter === 'NORMAL' && !isLow && !isCritical)

      return matchesSearch && matchesMarketplace && matchesStock
    })
  }, [items, search, marketplace, stockFilter])

  const totalQuantity = items.reduce((sum, item) => sum + item.quantity, 0)
  const totalAvailable = items.reduce((sum, item) => sum + item.available_stock, 0)

  const lowStockCount = items.filter(
    (item) => item.available_stock < item.safety_stock,
  ).length

  const criticalCount = items.filter(
    (item) => item.available_stock === item.safety_stock,
  ).length

  function getStockStatus(item: InventoryItem) {
    if (item.available_stock < item.safety_stock) {
      return { label: t.low, className: 'operational-warning' }
    }

    if (item.available_stock === item.safety_stock) {
      return { label: t.critical, className: 'operational-warning' }
    }

    return { label: t.normal, className: '' }
  }

  function formatDate(value: string) {
    const locale = language === 'ru' ? 'ru-RU' : language === 'ar' ? 'ar' : 'en-GB'

    return new Date(value).toLocaleString(locale, {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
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
          onClick={() => void loadInventory()}
          disabled={loading}
        >
          {t.refresh}
        </button>
      </div>

      {error && (
        <div className="operational-error">
          <p><AlertTriangle size={17} /> {error}</p>
          <button onClick={() => void loadInventory()}>{t.retry}</button>
        </div>
      )}

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.positions}</span>
          <strong>{items.length}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.total}</span>
          <strong>{totalQuantity}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.available}</span>
          <strong>{totalAvailable}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.warning}</span>
          <strong className={lowStockCount + criticalCount > 0 ? 'operational-warning' : ''}>
            {lowStockCount + criticalCount}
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

        <select value={stockFilter} onChange={(event) => setStockFilter(event.target.value)}>
          <option value="ALL">{t.allLevels}</option>
          <option value="LOW">{t.low}</option>
          <option value="CRITICAL">{t.critical}</option>
          <option value="NORMAL">{t.normal}</option>
        </select>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.marketplace}</th>
              <th>{t.sku}</th>
              <th>{t.warehouse}</th>
              <th>{t.quantity}</th>
              <th>{t.reserved}</th>
              <th>{t.available}</th>
              <th>{t.safety}</th>
              <th>{t.condition}</th>
              <th>{t.updated}</th>
            </tr>
          </thead>

          <tbody>
            {loading ? (
              <tr><td colSpan={9} className="operational-empty">{t.loading}</td></tr>
            ) : error ? (
              <tr><td colSpan={9} className="operational-empty">{t.loadError}</td></tr>
            ) : filteredItems.length === 0 ? (
              <tr><td colSpan={9} className="operational-empty">{t.empty}</td></tr>
            ) : (
              filteredItems.map((item) => {
                const stockStatus = getStockStatus(item)

                return (
                  <tr key={`${item.marketplace}-${item.sku}-${item.warehouse_id}`}>
                    <td>{item.marketplace === 'WB' ? 'Wildberries' : 'OZON'}</td>
                    <td><strong>{item.sku}</strong></td>
                    <td>
                      <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                        <Warehouse size={14} />
                        {item.warehouse_id}
                      </span>
                    </td>
                    <td>{item.quantity}</td>
                    <td>{item.reserved_quantity}</td>
                    <td><strong>{item.available_stock}</strong></td>
                    <td>{item.safety_stock}</td>
                    <td>
                      <strong className={stockStatus.className}>
                        {stockStatus.label}
                      </strong>
                    </td>
                    <td>{formatDate(item.updated_at)}</td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      <p className="operational-note">
        {t.shown} {filteredItems.length} {t.of} {items.length} {t.records}{' '}
        {t.explanation}
      </p>
    </section>
  )
}

export default Inventory
