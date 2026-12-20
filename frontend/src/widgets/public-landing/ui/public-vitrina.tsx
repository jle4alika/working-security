import { CommonFeaturesSection } from '@/widgets/public-landing/ui/common-features-section'
import { ConnectionStepsSection } from '@/widgets/public-landing/ui/connection-steps-section'
import { FaqSection } from '@/widgets/public-landing/ui/faq-section'
import { HeroSection } from '@/widgets/public-landing/ui/hero-section'
import { IndividualContactSection } from '@/widgets/public-landing/ui/individual-contact-section'
import { ModuleCatalogSection } from '@/widgets/public-landing/ui/module-catalog-section'
import { SpecialTariffSection } from '@/widgets/public-landing/ui/special-tariff-section'
import { StatsSection } from '@/widgets/public-landing/ui/stats-section'
import { TariffSection } from '@/widgets/public-landing/ui/tariff-section'

export function PublicVitrina() {
  return (
    <>
      <HeroSection />
      <StatsSection />
      <TariffSection />
      <CommonFeaturesSection />
      <SpecialTariffSection />
      <ModuleCatalogSection />
      <ConnectionStepsSection />
      <FaqSection />
      <IndividualContactSection />
    </>
  )
}