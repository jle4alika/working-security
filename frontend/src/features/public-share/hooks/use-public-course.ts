import { useMutation } from '@tanstack/react-query'

import { sendPublicCourseMessage } from '@/entities/chatbot-courses'

export function usePublicCourseDialog(token: string | undefined, learnerName: string) {
  return useMutation({
    mutationFn: (input: { action: string; text?: string; answerKey?: string | null }) =>
      sendPublicCourseMessage(token!, {
        learner_name: learnerName.trim(),
        action: input.action,
        text: input.text ?? '',
        answer_key: input.answerKey ?? null,
      }),
  })
}
