
import { useEffect, useState } from 'react'
import {
  Bot,
  Send,
  User,
  Sparkles,
  Package,
  Truck,
  AlertTriangle,
  BarChart3,
  LoaderCircle,
} from 'lucide-react'
import type { Language } from '../types'
import './OperationalPages.css'

interface AssistantProps {
  language: Language
}

type Message = {
  id: number
  role: 'assistant' | 'user'
  text: string
}

interface AssistantApiResponse {
  answer: string
  model: string
  language: Language
}

const translations = {
  ru: {
    eyebrow: 'ИНТЕЛЛЕКТУАЛЬНЫЙ ПОМОЩНИК',
    title: 'AI Assistant',
    subtitle: 'Ваш диалоговый помощник по управлению логистикой Ozon и Wildberries',
    chatInterface: 'Интерфейс чата',
    assistantName: 'Logistics AI Assistant',
    assistantDescription: 'Помощник по логистическим операциям',
    ready: 'Готов к диалогу',
    welcomeTitle: 'Чем могу помочь?',
    welcomeText: 'Задайте вопрос о работе логистики или выберите одну из предложенных тем.',
    suggestions: [
      'Какие товары требуют пополнения?',
      'Есть ли просроченные заказы?',
      'Какие сейчас критические риски?',
      'Покажи общую ситуацию по логистике',
    ],
    assistant: 'AI Assistant',
    user: 'Вы',
    placeholder: 'Задайте вопрос о вашей логистике...',
    inputLabel: 'Сообщение AI Assistant',
    send: 'Отправить',
    thinking: 'AI анализирует данные...',
    error: 'Не удалось получить ответ от AI Assistant.',
    connectionError: 'Проверьте, запущены ли backend и Ollama, и попробуйте ещё раз.',
    model: 'Модель',
    footer: 'Ответы формируются на основе актуальных данных AI Director. Управленческие действия требуют подтверждения человека.',
  },
  en: {
    eyebrow: 'INTELLIGENT ASSISTANT',
    title: 'AI Assistant',
    subtitle: 'Your conversational assistant for managing Ozon and Wildberries logistics',
    chatInterface: 'Chat interface',
    assistantName: 'Logistics AI Assistant',
    assistantDescription: 'Logistics operations assistant',
    ready: 'Ready to chat',
    welcomeTitle: 'How can I help?',
    welcomeText: 'Ask a question about your logistics operations or choose one of the suggested topics.',
    suggestions: [
      'Which products need replenishment?',
      'Are there any overdue orders?',
      'What are the current critical risks?',
      'Show me the overall logistics situation',
    ],
    assistant: 'AI Assistant',
    user: 'You',
    placeholder: 'Ask a question about your logistics...',
    inputLabel: 'AI Assistant message',
    send: 'Send',
    thinking: 'AI is analyzing the data...',
    error: 'Could not get a response from AI Assistant.',
    connectionError: 'Check that the backend and Ollama are running, then try again.',
    model: 'Model',
    footer: 'Answers are generated using current AI Director data. Management actions require human approval.',
  },
  ar: {
    eyebrow: 'المساعد الذكي',
    title: 'AI Assistant',
    subtitle: 'مساعد حواري لإدارة العمليات اللوجستية في Ozon وWildberries',
    chatInterface: 'واجهة المحادثة',
    assistantName: 'Logistics AI Assistant',
    assistantDescription: 'مساعد العمليات اللوجستية',
    ready: 'جاهز للمحادثة',
    welcomeTitle: 'كيف يمكنني المساعدة؟',
    welcomeText: 'اطرح سؤالاً حول عملياتك اللوجستية أو اختر أحد الموضوعات المقترحة.',
    suggestions: [
      'ما المنتجات التي تحتاج إلى إعادة التخزين؟',
      'هل توجد طلبات متأخرة؟',
      'ما المخاطر الحرجة الحالية؟',
      'اعرض الوضع اللوجستي العام',
    ],
    assistant: 'AI Assistant',
    user: 'أنت',
    placeholder: 'اطرح سؤالاً حول الخدمات اللوجستية...',
    inputLabel: 'رسالة المساعد الذكي',
    send: 'إرسال',
    thinking: 'يقوم الذكاء الاصطناعي بتحليل البيانات...',
    error: 'تعذر الحصول على رد من المساعد الذكي.',
    connectionError: 'تحقق من تشغيل الخادم وOllama، ثم حاول مرة أخرى.',
    model: 'النموذج',
    footer: 'تُنشأ الإجابات باستخدام بيانات AI Director الحالية. تتطلب الإجراءات الإدارية موافقة بشرية.',
  },
} satisfies Record<Language, Record<string, any>>

function renderMessageText(text: string) {
  return text.split(/(\*\*.*?\*\*)/g).map((part, index) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={index}>{part.slice(2, -2)}</strong>
    }

    return <span key={index}>{part}</span>
  })
}

function Assistant({ language }: AssistantProps) {
  const t = translations[language]
  const isArabic = language === 'ar'

  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      role: 'assistant',
      text: translations[language].welcomeTitle + '\n' +
        translations[language].welcomeText,
    },
  ])

  const [input, setInput] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')
  const [model, setModel] = useState('')

  useEffect(() => {
    setMessages((previous) =>
      previous.map((message) =>
        message.id === 1 && message.role === 'assistant'
          ? {
              ...message,
              text: translations[language].welcomeTitle + '\n' +
                translations[language].welcomeText,
            }
          : message,
      ),
    )
  }, [language])

  const suggestionIcons = [
    <Package size={17} key="package" />,
    <Truck size={17} key="truck" />,
    <AlertTriangle size={17} key="alert" />,
    <BarChart3 size={17} key="chart" />,
  ]

  const handleSend = async (messageText?: string) => {
    const text = (messageText ?? input).trim()

    if (!text || isSending) return

    const userMessage: Message = {
      id: Date.now(),
      role: 'user',
      text,
    }

    setMessages((previous) => [...previous, userMessage])
    setInput('')
    setError('')
    setIsSending(true)

    try {
      const response = await fetch('/api/v1/assistant/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
        body: JSON.stringify({
          message: text,
          language,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : t.error,
        )
      }

      const result = data as AssistantApiResponse

      if (!result.answer) {
        throw new Error(t.error)
      }

      setMessages((previous) => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'assistant',
          text: result.answer,
        },
      ])

      setModel(result.model || '')
    } catch (err) {
      console.error('AI Assistant request failed:', err)
      setError(
        err instanceof Error && err.message !== 'Failed to fetch'
          ? err.message
          : t.connectionError,
      )
    } finally {
      setIsSending(false)
    }
  }

  return (
    <div
      className="operational-page assistant-page"
      dir={isArabic ? 'rtl' : 'ltr'}
    >
      <div className="assistant-page-header">
        <div>
          <div className="assistant-eyebrow">
            <Sparkles size={15} />
            {t.eyebrow}
          </div>
          <h2>{t.title}</h2>
          <p>{t.subtitle}</p>
        </div>

        <div className="assistant-header-badge">
          <span className="assistant-status-dot" />
          {t.chatInterface}
        </div>
      </div>

      <section className="assistant-workspace">
        <div className="assistant-chat-header">
          <div className="assistant-brand">
            <div className="assistant-brand-icon">
              <Bot size={23} />
            </div>
            <div>
              <strong>{t.assistantName}</strong>
              <span>{t.assistantDescription}</span>
            </div>
          </div>

          <div className="assistant-chat-status">
            <span className="assistant-status-dot" />
            {isSending ? t.thinking : t.ready}
          </div>
        </div>

        <div className="assistant-chat-body">
          {messages.length === 1 && (
            <div className="assistant-welcome">
              <div className="assistant-welcome-icon">
                <Sparkles size={25} />
              </div>

              <h3>{t.welcomeTitle}</h3>
              <p>{t.welcomeText}</p>

              <div className="assistant-suggestions">
                {t.suggestions.map((suggestion, index) => (
                  <button
                    type="button"
                    key={suggestion}
                    onClick={() => handleSend(suggestion)}
                    disabled={isSending}
                    className="assistant-suggestion"
                  >
                    {suggestionIcons[index]}
                    <span>{suggestion}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="assistant-messages">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`assistant-message ${message.role}`}
              >
                <div className="assistant-message-avatar">
                  {message.role === 'assistant' ? (
                    <Bot size={18} />
                  ) : (
                    <User size={18} />
                  )}
                </div>

                <div className="assistant-message-content">
                  <div className="assistant-message-author">
                    {message.role === 'assistant' ? t.assistant : t.user}
                  </div>

                  <div className="assistant-message-bubble">
                    {renderMessageText(message.text)}
                  </div>
                </div>
              </div>
            ))}

            {isSending && (
              <div className="assistant-message assistant">
                <div className="assistant-message-avatar">
                  <Bot size={18} />
                </div>
                <div className="assistant-message-content">
                  <div className="assistant-message-author">
                    {t.assistant}
                  </div>
                  <div className="assistant-message-bubble assistant-loading">
                    <LoaderCircle size={17} className="assistant-spinner" />
                    {t.thinking}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {error && (
          <div className="assistant-error" role="alert">
            <AlertTriangle size={17} />
            <div>
              <strong>{t.error}</strong>
              <p>{error}</p>
            </div>
          </div>
        )}

        <form
          className="assistant-composer"
          onSubmit={(event) => {
            event.preventDefault()
            void handleSend()
          }}
        >
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder={t.placeholder}
            aria-label={t.inputLabel}
            maxLength={4000}
            disabled={isSending}
          />

          <button type="submit" disabled={!input.trim() || isSending}>
            {isSending ? (
              <LoaderCircle size={17} className="assistant-spinner" />
            ) : (
              <Send size={17} />
            )}
            <span>{t.send}</span>
          </button>
        </form>

        <div className="assistant-footnote">
          <Sparkles size={14} />
          <span>{t.footer}</span>
          {model && (
            <span className="assistant-model-label">
              {t.model}: {model}
            </span>
          )}
        </div>
      </section>
    </div>
  )
}

export default Assistant
