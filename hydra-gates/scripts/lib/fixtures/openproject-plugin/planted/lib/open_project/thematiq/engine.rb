# frozen_string_literal: true

module OpenProject::Thematiq
  class Engine < ::Rails::Engine
    include OpenProject::Plugins::ActsAsOpEngine
  end
end
