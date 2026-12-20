import { useMutation } from '@tanstack/react-query'

import { finishPublicExam, startPublicExam } from '@/entities/exams'

export function usePublicExamStart(token: string | undefined, learnerName: string) {
  return useMutation({
    mutationFn: () =>
      startPublicExam(token!, {
        learner_name: learnerName.trim(),
      }),
  })
}

export function usePublicExamFinish(token: string | undefined) {
  return useMutation({
    mutationFn: ({
      attemptId,
      answers,
    }: {
      attemptId: string
      answers: { question_id: string; option_id: string }[]
    }) => finishPublicExam(token!, attemptId, { answers }),
  })
}
