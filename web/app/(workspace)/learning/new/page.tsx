import NewLearningPage from '@/components/learning/NewLearningPage'
// fork (EduTrilha): criar atividade de aprendizagem é só do admin (spec 20261228-0008, D4).
import { ProtegeRotaDeAdmin } from '@/features/edutrilha/SoAdmin'

export default function Page() {
  return (
    <ProtegeRotaDeAdmin>
      <NewLearningPage />
    </ProtegeRotaDeAdmin>
  )
}
