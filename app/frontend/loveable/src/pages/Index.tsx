import { RestaurantAgent } from "@/components/RestaurantAgent";
import heroImage from "@/assets/hero-restaurant.jpg";

const Index = () => {
  return (
    <div className="min-h-screen bg-gradient-elegant">
      {/* Hero Section */}
      <section className="relative h-[45vh] overflow-hidden">
        <div 
          className="absolute inset-0 bg-cover bg-center"
          style={{
            backgroundImage: `url(${heroImage})`,
          }}
        >
          <div className="absolute inset-0 bg-gradient-to-br from-black/60 via-black/40 to-transparent" />
        </div>
        
        <div className="relative z-10 flex h-full items-center justify-center text-center">
          <div className="max-w-4xl px-6">
            <h1 className="mb-6 text-6xl font-bold text-white md:text-8xl">
              Your AI Restaurant
              <span className="bg-gradient-primary bg-clip-text text-transparent"> Assistant</span>
            </h1>
            <p className="mb-8 text-2xl text-white/90 md:text-3xl">
              Discover, book, and explore restaurants with AI-powered unified reservations, 
              curated menus, and intelligent recommendations.
            </p>
          </div>
        </div>
      </section>

      {/* Agent Interface */}
      <section className="relative z-20 -mt-16">
        <div className="container mx-auto px-6">
          <RestaurantAgent />
        </div>
      </section>

      {/* Features */}
      <section className="py-24">
        <div className="container mx-auto px-6">
          <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-4">
            <div className="text-center">
              <div className="mx-auto mb-4 h-12 w-12 rounded-lg bg-gradient-primary flex items-center justify-center">
                <svg className="h-6 w-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <h3 className="mb-2 text-lg font-semibold text-foreground">Unified Reservations</h3>
              <p className="text-base text-muted-foreground">Book across OpenTable, Resy, and more from one place</p>
            </div>
            
            <div className="text-center">
              <div className="mx-auto mb-4 h-12 w-12 rounded-lg bg-gradient-warm flex items-center justify-center">
                <svg className="h-6 w-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <h3 className="mb-2 text-lg font-semibold text-foreground">Smart Menus</h3>
              <p className="text-base text-muted-foreground">Standardized menu formats across all restaurants</p>
            </div>
            
            <div className="text-center">
              <div className="mx-auto mb-4 h-12 w-12 rounded-lg bg-secondary flex items-center justify-center">
                <svg className="h-6 w-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.196-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
              </div>
              <h3 className="mb-2 text-lg font-semibold text-foreground">Curated Reviews</h3>
              <p className="text-base text-muted-foreground">Enriched data from Eater, Michelin, and top critics</p>
            </div>
            
            <div className="text-center">
              <div className="mx-auto mb-4 h-12 w-12 rounded-lg bg-accent flex items-center justify-center">
                <svg className="h-6 w-6 text-foreground" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                </svg>
              </div>
              <h3 className="mb-2 text-lg font-semibold text-foreground">AI Calls</h3>
              <p className="text-base text-muted-foreground">Automated reservation calls with natural conversation</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Index;