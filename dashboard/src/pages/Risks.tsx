
import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle } from 'lucide-react'
import type { Language } from '../types'
import './OperationalPages.css'

interface RisksProps {
  language: Language
}

type Risk = {
  order_id: string
  marketplace: 'OZON' | 'WB'
  risk_type: string
  priority: 'HIGH' | 'MEDIUM' | 'LOW'
  description: string
  detected_at: string
}

type RisksResponse = {
  total_risks: number
  high_risks: number
  medium_risks: number
  risks: Risk[]
}

const translations = {
  ru: {
    title: 'Управление рисками',
    subtitle: 'Мониторинг логистических рисков и инцидентов OZON и Wildberries',
    refresh: 'Обновить',
    retry: 'Повторить',
    totalRisks: 'Всего рисков',
    high: 'Высокий приоритет',
    medium: 'Средний приоритет',
    search: 'Поиск по заказу, описанию или типу риска...',
    allMarketplaces: 'Все маркетплейсы',
    allPriorities: 'Все приоритеты',
    allTypes: 'Все типы рисков',
    order: 'Заказ',
    marketplace: 'Маркетплейс',
    type: 'Тип риска',
    priority: 'Приоритет',
    description: 'Описание',
    detected: 'Обнаружен',
    loading: 'Загружаем риски...',
    loadError: 'Не удалось загрузить риски',
    empty: 'Риски по выбранным фильтрам не найдены',
    shown: 'Показано',
    of: 'из',
    risks: 'рисков.',
    note: 'Приоритет HIGH обозначает высокий уровень риска и требует первоочередного внимания.',
    invalidResponse: 'Некорректный формат ответа API',
    fallbackError: 'Не удалось загрузить данные о рисках',
    priorities: {
      HIGH: 'Высокий',
      MEDIUM: 'Средний',
      LOW: 'Низкий',
    },
    types: {
      OVERDUE_DELIVERY: 'Просрочка доставки',
      ORDER_INCIDENT: 'Инцидент заказа',
    },
  },
  en: {
    title: 'Risk Management',
    subtitle: 'Monitor logistics risks and incidents across OZON and Wildberries',
    refresh: 'Refresh',
    retry: 'Retry',
    totalRisks: 'Total risks',
    high: 'High priority',
    medium: 'Medium priority',
    search: 'Search by order, description or risk type...',
    allMarketplaces: 'All marketplaces',
    allPriorities: 'All priorities',
    allTypes: 'All risk types',
    order: 'Order',
    marketplace: 'Marketplace',
    type: 'Risk type',
    priority: 'Priority',
    description: 'Description',
    detected: 'Detected at',
    loading: 'Loading risks...',
    loadError: 'Could not load risks',
    empty: 'No risks match the selected filters',
    shown: 'Showing',
    of: 'of',
    risks: 'risks.',
    note: 'HIGH priority indicates a high risk level and requires immediate attention.',
    invalidResponse: 'Invalid API response format',
    fallbackError: 'Could not load risk data',
    priorities: {
      HIGH: 'High',
      MEDIUM: 'Medium',
      LOW: 'Low',
    },
    types: {
      OVERDUE_DELIVERY: 'Overdue delivery',
      ORDER_INCIDENT: 'Order incident',
    },
  },
  ar: {
    title: 'إدارة المخاطر',
    subtitle: 'مراقبة المخاطر اللوجستية والحوادث في OZON وWildberries',
    refresh: 'تحديث',
    retry: 'إعادة المحاولة',
    totalRisks: 'إجمالي المخاطر',
    high: 'أولوية عالية',
    medium: 'أولوية متوسطة',
    search: 'ابحث عن طريق الطلب أو الوصف أو نوع الخطر...',
    allMarketplaces: 'جميع الأسواق',
    allPriorities: 'جميع الأولويات',
    allTypes: 'جميع أنواع المخاطر',
    order: 'الطلب',
    marketplace: 'السوق',
    type: 'نوع الخطر',
    priority: 'الأولوية',
    description: 'الوصف',
    detected: 'وقت الاكتشاف',
    loading: 'جارٍ تحميل المخاطر...',
    loadError: 'تعذر تحميل المخاطر',
    empty: 'لا توجد مخاطر تطابق عوامل التصفية المحددة',
    shown: 'عرض',
    of: 'من',
    risks: 'مخاطر.',
    note: 'تشير الأولوية HIGH إلى مستوى خطر مرتفع وتتطلب اهتماماً فورياً.',
    invalidResponse: 'تنسيق استجابة API غير صالح',
    fallbackError: 'تعذر تحميل بيانات المخاطر',
    priorities: {
      HIGH: 'عالية',
      MEDIUM: 'متوسطة',
      LOW: 'منخفضة',
    },
    types: {
      OVERDUE_DELIVERY: 'تأخر التسليم',
      ORDER_INCIDENT: 'حادث في الطلب',
    },
  },
} satisfies Record<Language, Record<string, any>>

function Risks({ language }: RisksProps) {
  const t = translations[language]
  const locale = language === 'ar' ? 'ar' : language === 'en' ? 'en' : 'ru-RU'

  const [data, setData] = useState<RisksResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplaceFilter, setMarketplaceFilter] = useState('ALL')
  const [priorityFilter, setPriorityFilter] = useState('ALL')
  const [typeFilter, setTypeFilter] = useState('ALL')

  async function loadRisks() {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/risks/overview')

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`)
      }

      const result: RisksResponse = await response.json()

      if (!Array.isArray(result.risks)) {
        throw new Error(t.invalidResponse)
      }

      setData(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : t.fallbackError)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadRisks()
  }, [])

  const risks = data?.risks ?? []

  const filteredRisks = useMemo(() => {
    return risks.filter((risk) => {
      const query = search.toLowerCase()

      const matchesSearch =
        risk.order_id.toLowerCase().includes(query) ||
        risk.description.toLowerCase().includes(query) ||
        risk.risk_type.toLowerCase().includes(query)

      const matchesMarketplace =
        marketplaceFilter === 'ALL' || risk.marketplace === marketplaceFilter

      const matchesPriority =
        priorityFilter === 'ALL' || risk.priority === priorityFilter

      const matchesType = typeFilter === 'ALL' || risk.risk_type === typeFilter

      return matchesSearch && matchesMarketplace && matchesPriority && matchesType
    })
  }, [risks, search, marketplaceFilter, priorityFilter, typeFilter])

  function getPriorityClass(priority: string) {
    return priority === 'HIGH' ? 'operational-warning' : ''
  }

  function formatDate(value: string) {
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
          onClick={() => void loadRisks()}
          disabled={loading}
        >
          {t.refresh}
        </button>
      </div>

      {error && (
        <div className="operational-error">
          <p><AlertTriangle size={17} /> {error}</p>
          <button onClick={() => void loadRisks()}>{t.retry}</button>
        </div>
      )}

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.totalRisks}</span>
          <strong>{data?.total_risks ?? '—'}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.high}</span>
          <strong className="operational-warning">
            {data?.high_risks ?? '—'}
          </strong>
        </div>
        <div className="operational-kpi">
          <span>{t.medium}</span>
          <strong>{data?.medium_risks ?? '—'}</strong>
        </div>
      </div>

      <div className="operational-toolbar">
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder={t.search}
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
          value={priorityFilter}
          onChange={(event) => setPriorityFilter(event.target.value)}
        >
          <option value="ALL">{t.allPriorities}</option>
          {Object.entries(t.priorities).map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>

        <select
          value={typeFilter}
          onChange={(event) => setTypeFilter(event.target.value)}
        >
          <option value="ALL">{t.allTypes}</option>
          {Object.entries(t.types).map(([value, label]) => (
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
              <th>{t.priority}</th>
              <th>{t.description}</th>
              <th>{t.detected}</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={6} className="operational-empty">{t.loading}</td></tr>
            ) : error ? (
              <tr><td colSpan={6} className="operational-empty">{t.loadError}</td></tr>
            ) : filteredRisks.length === 0 ? (
              <tr><td colSpan={6} className="operational-empty">{t.empty}</td></tr>
            ) : (
              filteredRisks.map((risk, index) => (
                <tr key={`${risk.order_id}-${risk.risk_type}-${index}`}>
                  <td><strong>{risk.order_id}</strong></td>
                  <td>{risk.marketplace}</td>
                  <td>
                    {t.types[risk.risk_type as keyof typeof t.types] ?? risk.risk_type}
                  </td>
                  <td>
                    <strong className={getPriorityClass(risk.priority)}>
                      {t.priorities[risk.priority as keyof typeof t.priorities] ?? risk.priority}
                    </strong>
                  </td>
                  <td>{risk.description}</td>
                  <td>{formatDate(risk.detected_at)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <p className="operational-note">
        {t.shown} {filteredRisks.length} {t.of} {risks.length} {t.risks}{' '}
        {t.note}
      </p>
    </section>
  )
}

export default Risks
